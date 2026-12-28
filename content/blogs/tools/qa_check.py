#!/usr/bin/env python3
"""Automated QA validator for Timberkala blog HTML files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from blog_utils import (  # noqa: E402
    COLLECTIONS_PATH,
    extract_direct_answer_text,
    find_calendar_entry_for_file,
    load_calendar,
    parse_leading_comment,
    strip_tags,
)

PLACEHOLDER_PATTERNS = [
    (re.compile(r"\blorem\b", re.I), "Contains 'lorem' placeholder"),
    (re.compile(r"\bTODO\b"), "Contains 'TODO' placeholder"),
    (re.compile(r"\["), "Contains '[' bracket placeholder"),
]


def load_known_handles() -> tuple[set[str], set[str]]:
    """Return (collection_handles, product_handles) from cached collections.json."""
    if not COLLECTIONS_PATH.exists():
        return set(), set()
    data = json.loads(COLLECTIONS_PATH.read_text(encoding="utf-8"))
    cols = {
        c["handle"] if isinstance(c, dict) else str(c)
        for c in data.get("collections", [])
    }
    prods = {
        p["handle"] if isinstance(p, dict) else str(p)
        for p in data.get("products", [])
    }
    return cols, prods


def check_file(
    file_path: Path,
    calendar: dict,
    known_collections: set[str],
    known_products: set[str],
    strict: bool = False,
) -> tuple[bool, list[str], list[str]]:
    """Run all playbook checks on a single HTML blog file."""
    failures: list[str] = []
    warnings: list[str] = []

    if not file_path.exists():
        return False, [f"File not found: {file_path}"], []

    raw_html = file_path.read_text(encoding="utf-8")
    meta, body_html, has_comment = parse_leading_comment(raw_html)
    entry = find_calendar_entry_for_file(file_path, calendar)
    is_legacy = bool(entry and int(entry.get("id", 999)) <= 5) and not strict

    # 1. Leading metadata comment
    if not has_comment:
        failures.append("Missing leading HTML metadata comment")

    # 2. Body wrapper check
    if "tk-article-wrapper" not in body_html:
        failures.append("Missing .tk-article-wrapper container")

    # 3. Placeholder checks
    for pat, msg in PLACEHOLDER_PATTERNS:
        if pat.search(body_html) or pat.search(meta.get("meta_title", "")) or pat.search(meta.get("meta_description", "")):
            failures.append(msg)

    # 4. Word count (1,400 - 2,500)
    words = len(strip_tags(body_html).split())
    if words < 1400 or words > 2500:
        failures.append(f"Word count {words} outside 1400-2500 range")

    # 5. Direct-answer box (40 - 60 words)
    da_text = extract_direct_answer_text(body_html)
    da_words = len(da_text.split()) if da_text else 0
    if da_words == 0:
        failures.append("Missing .tk-direct-answer-box__text")
    elif da_words < 40 or da_words > 60:
        msg = f"Direct-answer word count {da_words} outside 40-60 range"
        if is_legacy and 35 <= da_words <= 75:
            warnings.append(f"[legacy] {msg}")
        else:
            failures.append(msg)

    # 6. FAQ count (>= 5)
    faq_count = len(re.findall(r'class=["\'][^"\']*tk-article-faq-item["\']', body_html))
    if faq_count < 5:
        msg = f"FAQ items {faq_count} < 5"
        if is_legacy and faq_count >= 4:
            warnings.append(f"[legacy] {msg}")
        else:
            failures.append(msg)

    # 7. Structural elements (TOC, H2s, table or ol, showcase)
    if "tk-article-toc" not in body_html:
        failures.append("Missing .tk-article-toc table of contents")
    h2_count = len(re.findall(r"<h2\b", body_html, flags=re.I))
    if h2_count < 6:
        failures.append(f"H2 count {h2_count} < 6")
    if "tk-comparison-table" not in body_html and "<ol" not in body_html.lower():
        failures.append("Missing comparison table (.tk-comparison-table) or numbered list (<ol>)")
    if "tk-curated-showcase" not in body_html:
        failures.append("Missing .tk-curated-showcase section")

    # 8. Internal store links (>= 3, valid handles)
    store_links = re.findall(r'href=["\'](/(collections|products)/([a-z0-9-]+))["\']', body_html)
    if len(store_links) < 3:
        msg = f"Internal store links count {len(store_links)} < 3"
        if is_legacy and len(store_links) >= 2:
            warnings.append(f"[legacy] {msg}")
        else:
            failures.append(msg)

    for full_path, kind, handle in store_links:
        if kind == "collections" and known_collections and handle != "all" and handle not in known_collections:
            msg = f"Unknown collection handle in link: {full_path}"
            if is_legacy:
                warnings.append(f"[legacy] {msg}")
            else:
                failures.append(msg)
        elif kind == "products" and known_products and handle not in known_products:
            msg = f"Unknown product handle in link: {full_path}"
            if is_legacy:
                warnings.append(f"[legacy] {msg}")
            else:
                failures.append(msg)

    # 9. Interlinking to published blog posts (>= 2 once >= 2 posts are published)
    published_posts = [
        p for p in calendar.get("posts", [])
        if p.get("status") == "published" and p.get("id") != (entry.get("id") if entry else None)
    ]
    if len(published_posts) >= 2 and not is_legacy:
        blog_links = re.findall(r'href=["\'](?:https?://[^/"\']+)?(/blogs/[^"\']+)["\']', body_html)
        if len(blog_links) < 2:
            failures.append(f"Blog internal links {len(blog_links)} < 2 (store has {len(published_posts)} published posts)")

    # 10. Meta title & description lengths
    meta_title = meta.get("meta_title", "")
    meta_desc = meta.get("meta_description", "")
    if not meta_title:
        failures.append("Missing Meta Title in leading comment")
    else:
        if not meta_title.endswith("| Timberkala"):
            failures.append("Meta Title must end with '| Timberkala'")
        if len(meta_title) > 60:
            msg = f"Meta Title length {len(meta_title)} > 60 chars"
            if is_legacy and len(meta_title) <= 75:
                warnings.append(f"[legacy] {msg}")
            else:
                failures.append(msg)

    if not meta_desc:
        failures.append("Missing Meta Description in leading comment")
    elif len(meta_desc) < 140 or len(meta_desc) > 160:
        msg = f"Meta Description length {len(meta_desc)} outside 140-160 chars"
        if is_legacy and 130 <= len(meta_desc) <= 170:
            warnings.append(f"[legacy] {msg}")
        else:
            failures.append(msg)

    # 11. Slug uniqueness within editorial-calendar.json
    slug = meta.get("slug") or (entry.get("slug") if entry else "")
    if not slug:
        failures.append("Missing Slug in leading comment and calendar")
    else:
        matching_slugs = [p for p in calendar.get("posts", []) if p.get("slug") == slug]
        if len(matching_slugs) > 1:
            failures.append(f"Duplicate slug '{slug}' in editorial-calendar.json")

    passed = len(failures) == 0
    return passed, failures, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="QA checker for Timberkala blog HTML posts.")
    parser.add_argument("files", nargs="+", help="HTML file path(s) to check")
    parser.add_argument("--strict", action="store_true", help="Apply strict new-post rules even to legacy posts 01-05")
    args = parser.parse_args()

    calendar = load_calendar()
    known_cols, known_prods = load_known_handles()

    all_passed = True
    for f in args.files:
        path = Path(f)
        passed, failures, warnings = check_file(path, calendar, known_cols, known_prods, strict=args.strict)
        status = "PASS" if passed else "FAIL"
        print(f"{status}: {path}")
        for w in warnings:
            print(f"  WARN: {w}")
        for fail in failures:
            print(f"  FAIL: {fail}")
        if not passed:
            all_passed = False

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
