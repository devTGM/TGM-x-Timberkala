"""Shared utilities for Timberkala blog QA and Shopify publishing tools."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
BLOGS_DIR = TOOLS_DIR.parent
REPO_ROOT = BLOGS_DIR.parent.parent
CALENDAR_PATH = BLOGS_DIR / "editorial-calendar.json"
COLLECTIONS_PATH = TOOLS_DIR / "collections.json"
ENV_PATH = BLOGS_DIR / ".env"
PUBLISH_LOG_PATH = BLOGS_DIR / "publish-log.md"


def load_env(path: Path = ENV_PATH) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file without external dependencies."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and ((val[0] == val[-1] == '"') or (val[0] == val[-1] == "'")):
            val = val[1:-1]
        env[key] = val
    return env


def set_env_value(key: str, value: str, path: Path = ENV_PATH) -> None:
    """Set or append KEY=VALUE in an .env file while preserving other lines."""
    lines: list[str] = []
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()

    prefix = f"{key}="
    updated = False
    new_lines: list[str] = []
    for line in lines:
        if line.startswith(prefix):
            new_lines.append(f"{key}={value}")
            updated = True
        else:
            new_lines.append(line)

    if not updated:
        new_lines.append(f"{key}={value}")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def load_calendar(path: Path = CALENDAR_PATH) -> dict[str, Any]:
    """Load editorial-calendar.json."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_calendar(data: dict[str, Any], path: Path = CALENDAR_PATH) -> None:
    """Write editorial-calendar.json cleanly."""
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def strip_tags(fragment: str) -> str:
    """Remove HTML tags and normalize whitespace."""
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_direct_answer_text(body_html: str) -> str:
    """Extract plain text from .tk-direct-answer-box__text."""
    m = re.search(
        r'<p[^>]*class=["\'][^"\']*tk-direct-answer-box__text[^"\']*["\'][^>]*>(.*?)</p>',
        body_html,
        flags=re.S | re.I,
    )
    if not m:
        return ""
    return strip_tags(m.group(1))


def parse_leading_comment(raw_html: str) -> tuple[dict[str, str], str, bool]:
    """Parse leading metadata HTML comment and return (meta_dict, body_html, has_comment)."""
    m = re.match(r"^\s*<!--(.*?)-->\s*", raw_html, flags=re.S)
    if not m:
        return {}, raw_html.strip(), False

    comment_text = m.group(1)
    body_html = raw_html[m.end():].strip()
    meta: dict[str, str] = {}

    for line in comment_text.splitlines():
        clean = line.strip()
        if not clean or set(clean) == {"="}:
            continue
        if clean.startswith("TIMBERKALA EDITORIAL BLOG POST"):
            parts = clean.split()
            if parts and parts[-1].isdigit():
                meta["id"] = str(int(parts[-1]))
            continue
        if ":" in clean:
            key, val = clean.split(":", 1)
            norm_key = re.sub(r"[^a-z0-9]+", "_", key.strip().lower()).strip("_")
            meta[norm_key] = val.strip()

    # Normalize legacy vs playbook keys
    normalized: dict[str, str] = {}
    normalized["id"] = meta.get("id", "")
    normalized["primary_keyword"] = (
        meta.get("primary_keyword")
        or meta.get("target_keyword_primary")
        or meta.get("target_keywords_primary")
        or ""
    )
    normalized["secondary_keywords"] = (
        meta.get("secondary_keywords")
        or meta.get("secondary_target_keywords")
        or ""
    )
    normalized["intent"] = meta.get("intent", "")
    normalized["meta_title"] = meta.get("meta_title", "")
    normalized["meta_description"] = meta.get("meta_description", "")
    normalized["excerpt"] = meta.get("excerpt") or extract_direct_answer_text(body_html)
    normalized["tags"] = meta.get("tags", "")

    slug = meta.get("slug", "")
    if not slug and meta.get("target_url"):
        # e.g. "/blogs/journal/foo (or /blogs/blogs/bar-baz)" -> take last slug
        urls = re.findall(r"/blogs/[a-z0-9-]+/([a-z0-9-]+)", meta["target_url"])
        if urls:
            slug = urls[-1]
    normalized["slug"] = slug

    return normalized, body_html, True


def find_calendar_entry_for_file(
    file_path: Path, calendar: dict[str, Any]
) -> dict[str, Any] | None:
    """Locate matching calendar entry by relative path, id prefix, or slug."""
    try:
        rel = file_path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        rel = file_path.as_posix()

    for post in calendar.get("posts", []):
        if post.get("file") == rel:
            return post

    m = re.match(r"^(\d+)-(.+)\.html$", file_path.name)
    if m:
        eid = int(m.group(1))
        for post in calendar.get("posts", []):
            if post.get("id") == eid:
                return post
    return None
