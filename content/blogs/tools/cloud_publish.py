#!/usr/bin/env python3
"""Cloud runner for Timberkala daily Shopify blog publishing (GitHub Actions).

Handles ephemeral .env materialization from environment secrets, catch-up /
single-post publishing, optional Gemini auto-drafting with qa_check repair when
no drafted post is due, and automatic persistence of rotated Shopify OAuth
tokens back to GitHub Repository Secrets.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from blog_utils import (  # noqa: E402
    BLOGS_DIR,
    CALENDAR_PATH,
    ENV_PATH,
    REPO_ROOT,
    load_calendar,
    load_env,
    save_calendar,
)
from qa_check import check_file, load_known_handles  # noqa: E402

IST = ZoneInfo("Asia/Kolkata")
SHOPIFY_SCRIPT = TOOLS_DIR / "shopify_blog.py"
PLAYBOOK_PATH = BLOGS_DIR / "BLOG_PLAYBOOK.md"

ENV_KEYS = (
    "SHOPIFY_STORE_DOMAIN",
    "SHOPIFY_BLOG_ID",
    "SHOPIFY_API_VERSION",
    "SHOPIFY_CLIENT_ID",
    "SHOPIFY_CLIENT_SECRET",
    "SHOPIFY_ADMIN_TOKEN",
    "SHOPIFY_REFRESH_TOKEN",
    "SHOPIFY_TOKEN_EXPIRES_AT",
    "SHOPIFY_FORCE_IPV4",
)
ROTATING_SECRET_KEYS = (
    "SHOPIFY_ADMIN_TOKEN",
    "SHOPIFY_REFRESH_TOKEN",
    "SHOPIFY_TOKEN_EXPIRES_AT",
)


def _materialize_runtime_env() -> tuple[bool, dict[str, str]]:
    """Create content/blogs/.env from process env if absent; return (created_new, initial_values)."""
    if ENV_PATH.exists():
        initial = load_env()
        return False, {k: initial.get(k, "") for k in ENV_KEYS}

    required = ("SHOPIFY_STORE_DOMAIN", "SHOPIFY_BLOG_ID", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET")
    missing = [k for k in required if not os.environ.get(k, "").strip()]
    if missing:
        raise RuntimeError(
            "Missing required GitHub Secrets / environment variables: " + ", ".join(missing)
        )
    if not (os.environ.get("SHOPIFY_REFRESH_TOKEN", "").strip() or os.environ.get("SHOPIFY_ADMIN_TOKEN", "").strip()):
        raise RuntimeError(
            "Missing SHOPIFY_REFRESH_TOKEN (or SHOPIFY_ADMIN_TOKEN) secret in GitHub Actions."
        )

    values: dict[str, str] = {}
    lines: list[str] = []
    for key in ENV_KEYS:
        val = os.environ.get(key, "").strip()
        if not val and key == "SHOPIFY_API_VERSION":
            val = "2025-10"
        if not val and key == "SHOPIFY_FORCE_IPV4":
            val = "0"
        values[key] = val
        if val:
            lines.append(f"{key}={val}")

    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True, values


def _github_api_request(
    url: str, token: str, method: str = "GET", payload: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Call GitHub REST API with JSON payload."""
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "timberkala-cloud-publisher",
            **({"Content-Type": "application/json"} if body is not None else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else {}


def _encrypt_secret_for_github(public_key_b64: str, secret_value: str) -> str:
    """Encrypt a secret using PyNaCl SealedBox as required by GitHub Actions Secrets API."""
    from nacl import encoding, public

    pub_key = public.PublicKey(public_key_b64.encode("utf-8"), encoding.Base64Encoder())
    sealed_box = public.SealedBox(pub_key)
    encrypted = sealed_box.encrypt(secret_value.encode("utf-8"))
    return base64.b64encode(encrypted).decode("utf-8")


def sync_rotated_secrets(initial_values: dict[str, str], dry_run: bool) -> list[str]:
    """Persist rotated Shopify OAuth tokens back to GitHub Actions Secrets."""
    if dry_run or not ENV_PATH.exists():
        return []

    current = load_env()
    changed = {
        k: current.get(k, "")
        for k in ROTATING_SECRET_KEYS
        if current.get(k, "") and current.get(k, "") != initial_values.get(k, "")
    }
    if not changed:
        return []

    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    secrets_pat = (
        os.environ.get("REPO_SECRETS_TOKEN", "").strip()
        or os.environ.get("GH_SECRETS_TOKEN", "").strip()
    )
    if not repo:
        print("Rotated Shopify tokens detected, skipping GitHub secret sync outside GitHub Actions.")
        return []
    if not secrets_pat:
        raise RuntimeError(
            "Shopify rotated SHOPIFY_REFRESH_TOKEN/SHOPIFY_ADMIN_TOKEN during this run, "
            "but REPO_SECRETS_TOKEN secret is not configured. Add a fine-grained PAT with "
            "Actions Secrets read/write permission so future scheduled runs stay authorized."
        )

    pub = _github_api_request(
        f"https://api.github.com/repos/{repo}/actions/secrets/public-key", secrets_pat
    )
    key_id = pub["key_id"]
    key_b64 = pub["key"]

    updated_keys: list[str] = []
    for name, value in changed.items():
        encrypted_value = _encrypt_secret_for_github(key_b64, value)
        _github_api_request(
            f"https://api.github.com/repos/{repo}/actions/secrets/{name}",
            secrets_pat,
            method="PUT",
            payload={"encrypted_value": encrypted_value, "key_id": key_id},
        )
        updated_keys.append(name)
        print(f"Synced rotated secret to GitHub Actions: {name}")
    return updated_keys


def _run_shopify_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Run shopify_blog.py cleanly and return CompletedProcess."""
    return subprocess.run(
        [sys.executable, str(SHOPIFY_SCRIPT), *args],
        cwd=str(REPO_ROOT),
        text=True,
        capture_output=True,
    )


def _call_gemini(prompt: str, api_key: str, model: str = "gemini-2.5-flash") -> str:
    """Invoke Gemini generateContent REST API using stdlib urllib."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 8192},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {json.dumps(data)[:400]}")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip()
    # Strip optional markdown code fences
    text = re.sub(r"^```(?:html)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _auto_draft_next_planned(dry_run: bool) -> int | None:
    """Draft and QA-validate the earliest overdue planned entry via Gemini API."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    if not dry_run:
        col_res = _run_shopify_cli("list-collections")
        if col_res.returncode != 0:
            print(f"Warning: collection sync failed before drafting: {col_res.stderr}", file=sys.stderr)

    calendar = load_calendar()
    today_ist = datetime.now(IST).date().isoformat()
    planned = [
        p
        for p in sorted(calendar.get("posts", []), key=lambda x: (x["date"], int(x["id"])))
        if p.get("date", "") <= today_ist and p.get("status") == "planned"
    ]
    if not planned:
        return None

    entry = planned[0]
    playbook = PLAYBOOK_PATH.read_text(encoding="utf-8") if PLAYBOOK_PATH.exists() else ""
    known_cols, known_prods = load_known_handles()
    published = [
        {"id": p["id"], "title": p["title"], "url": p["url"]}
        for p in calendar.get("posts", [])
        if p.get("status") == "published" and p.get("url")
    ][-12:]

    base_prompt = f"""Write a complete Timberkala blog post HTML file matching BLOG_PLAYBOOK.md strictly.
Return ONLY raw HTML starting with the leading `<!--` metadata comment block and ending with `</div>`.

Calendar Entry:
{json.dumps(entry, indent=2)}

Verified Collection Handles (sample — stick strictly to entry['links'] + these handles):
{json.dumps(sorted(known_cols)[:80])}

Verified Product Handles:
{json.dumps(sorted(known_prods)[:40])}

Published Posts Available for Interlinking (link at least 2 with relative /blogs/blogs/<slug> paths):
{json.dumps(published, indent=2)}

Hard QA Constraints (must pass qa_check.py on first try):
- Body word count strictly between 1500 and 2100 words (excluding leading HTML comment).
- Direct-answer box `.tk-direct-answer-box__text`: strictly 42 to 56 words.
- Meta Title: <= 60 chars, ending with ` | Timberkala`.
- Meta Description: strictly 145 to 158 chars.
- No square brackets `[` or `TODO` or `lorem`.
- Minimum 6 `<h2>` sections with unique kebab-case `id` matching `.tk-article-toc`.
- Include `.tk-comparison-table` or `<ol>` AND `.tk-curated-showcase` AND >= 5 `.tk-article-faq-item` Q&As.

Playbook:
{playbook}
"""

    target_rel = entry.get("file") or f"content/blogs/queue/{int(entry['id']):02d}-{entry['slug']}.html"
    target_path = REPO_ROOT / target_rel
    target_path.parent.mkdir(parents=True, exist_ok=True)

    html_output = _call_gemini(base_prompt, api_key)
    for attempt in range(3):
        target_path.write_text(html_output + "\n", encoding="utf-8")
        passed, failures, _ = check_file(target_path, calendar, known_cols, known_prods)
        if passed:
            entry["status"] = "drafted"
            entry["file"] = target_rel
            if "auto_published_unreviewed" not in entry["flags"]:
                entry["flags"].append("auto_published_unreviewed")
            save_calendar(calendar)
            print(f"Auto-drafted and QA-passed ID {entry['id']}: {target_rel}")
            return int(entry["id"])
        if attempt == 2:
            target_path.unlink(missing_ok=True)
            raise RuntimeError(f"Auto-drafted ID {entry['id']} failed QA after retries: {failures}")
        repair_prompt = (
            f"Fix ALL of the following qa_check.py failures in this HTML post and return the complete fixed HTML only:\n"
            f"Failures: {json.dumps(failures)}\n\nCurrent HTML:\n{html_output}"
        )
        html_output = _call_gemini(repair_prompt, api_key)

    return None


def _write_summary(
    mode: str, published_lines: list[str], rotated_keys: list[str], note: str = ""
) -> None:
    """Append execution details to GITHUB_STEP_SUMMARY when available."""
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not summary_path:
        return
    rows = "\n".join(f"- {line}" for line in published_lines) or "- None"
    sync_note = ", ".join(rotated_keys) if rotated_keys else "No token rotation occurred"
    content = (
        f"## Timberkala Daily Blog Publish (`{mode}`)\n\n"
        f"**Run Time (IST):** {datetime.now(IST).strftime('%Y-%m-%d %H:%M:%S IST')}\n\n"
        f"### Output\n{rows}\n\n"
        f"### OAuth Secret Sync\n- {sync_note}\n"
        + (f"\n### Note\n- {note}\n" if note else "")
    )
    with open(summary_path, "a", encoding="utf-8") as fh:
        fh.write(content)


def _publish_one(dry_run: bool) -> tuple[int, str]:
    """Run publish-next (with optional Gemini auto-draft fallback on exit code 3)."""
    args = ["publish-next"] + (["--dry-run"] if dry_run else [])
    res = _run_shopify_cli(*args)
    if res.stdout:
        print(res.stdout, end="")
    if res.stderr:
        print(res.stderr, end="", file=sys.stderr)

    if res.returncode == 0:
        return 0, res.stdout.strip()

    if res.returncode == 3:
        drafted_id = _auto_draft_next_planned(dry_run=dry_run)
        if drafted_id is not None:
            pub_args = ["publish", str(drafted_id)] + (["--dry-run"] if dry_run else [])
            pub_res = _run_shopify_cli(*pub_args)
            if pub_res.stdout:
                print(pub_res.stdout, end="")
            if pub_res.stderr:
                print(pub_res.stderr, end="", file=sys.stderr)
            return pub_res.returncode, pub_res.stdout.strip()

    return res.returncode, (res.stdout or res.stderr).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Cloud runner for Timberkala blog publishing")
    parser.add_argument(
        "--mode",
        choices=("publish-next", "catch-up", "publish-id"),
        default="publish-next",
    )
    parser.add_argument("--max-posts", type=int, default=1)
    parser.add_argument("--post-id", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-secret-sync", action="store_true")
    args = parser.parse_args()

    created_env, initial_values = _materialize_runtime_env()
    published_lines: list[str] = []
    rotated_keys: list[str] = []
    exit_code = 0
    note = ""

    try:
        if args.mode == "publish-id":
            if args.post_id <= 0:
                print("--post-id must be > 0 for mode=publish-id", file=sys.stderr)
                return 2
            cli_args = ["publish", str(args.post_id)] + (["--dry-run"] if args.dry_run else [])
            res = _run_shopify_cli(*cli_args)
            if res.stdout:
                print(res.stdout, end="")
            if res.stderr:
                print(res.stderr, end="", file=sys.stderr)
            exit_code = res.returncode
            if exit_code == 0 and res.stdout.strip():
                published_lines.append(res.stdout.strip())
        elif args.mode == "catch-up":
            limit = max(1, args.max_posts)
            for _ in range(limit):
                rc, out = _publish_one(dry_run=args.dry_run)
                if rc == 0:
                    published_lines.append(out.splitlines()[-1] if out else "Published")
                    if args.dry_run:
                        note = "Dry-run stopped after 1st post (no state mutated)."
                        break
                elif rc == 3:
                    note = "Stopped when no more due approved/drafted/planned posts remained."
                    exit_code = 0 if published_lines else 3
                    break
                else:
                    exit_code = rc
                    note = out
                    break
        else:
            rc, out = _publish_one(dry_run=args.dry_run)
            exit_code = rc
            if rc == 0 and out:
                published_lines.append(out.splitlines()[-1])
            elif rc == 3:
                note = (
                    "NEEDS_DRAFT: No due approved or drafted post for today (IST), "
                    "and GEMINI_API_KEY is not configured for cloud auto-drafting."
                )

        if not args.skip_secret_sync:
            rotated_keys = sync_rotated_secrets(initial_values, dry_run=args.dry_run)
    finally:
        if created_env and ENV_PATH.exists():
            ENV_PATH.unlink()

    _write_summary(args.mode, published_lines, rotated_keys, note=note)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
