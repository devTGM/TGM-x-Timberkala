#!/usr/bin/env python3
"""Shopify Admin GraphQL CLI for Timberkala daily blog publishing."""

from __future__ import annotations

import argparse
import hashlib
import hmac as hmac_lib
import http.server
import json
import secrets
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from blog_utils import (  # noqa: E402
    COLLECTIONS_PATH,
    PUBLISH_LOG_PATH,
    REPO_ROOT,
    load_calendar,
    load_env,
    parse_leading_comment,
    save_calendar,
    set_env_value,
)
from qa_check import check_file, load_known_handles  # noqa: E402

IST = ZoneInfo("Asia/Kolkata")

if load_env().get("SHOPIFY_FORCE_IPV4", "1") != "0":
    _orig_getaddrinfo = socket.getaddrinfo

    def _ipv4_getaddrinfo(
        host: Any, port: Any, family: int = 0, type: int = 0, proto: int = 0, flags: int = 0
    ) -> Any:
        return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)

    socket.getaddrinfo = _ipv4_getaddrinfo  # type: ignore[assignment]


class ShopifyConfigError(RuntimeError):
    """Raised when .env credentials or required settings are missing."""


class ShopifyAPIError(RuntimeError):
    """Raised when Shopify GraphQL or OAuth returns an error."""


def get_config() -> dict[str, str]:
    """Load and validate Shopify config from content/blogs/.env."""
    env = load_env()
    domain = env.get("SHOPIFY_STORE_DOMAIN", "").strip()
    if not domain or domain == "your-store.myshopify.com":
        raise ShopifyConfigError(
            "SHOPIFY_STORE_DOMAIN is not configured in content/blogs/.env"
        )
    domain = domain.removeprefix("https://").removeprefix("http://").rstrip("/")
    api_version = env.get("SHOPIFY_API_VERSION", "2025-10").strip() or "2025-10"
    return {
        "domain": domain,
        "blog_id": env.get("SHOPIFY_BLOG_ID", "").strip(),
        "api_version": api_version,
        "admin_token": env.get("SHOPIFY_ADMIN_TOKEN", "").strip(),
        "refresh_token": env.get("SHOPIFY_REFRESH_TOKEN", "").strip(),
        "token_expires_at": env.get("SHOPIFY_TOKEN_EXPIRES_AT", "").strip(),
        "client_id": env.get("SHOPIFY_CLIENT_ID", "").strip(),
        "client_secret": env.get("SHOPIFY_CLIENT_SECRET", "").strip(),
    }


def _oauth_token_request(domain: str, form_params: dict[str, str]) -> dict[str, Any]:
    """POST form-urlencoded parameters to Shopify's OAuth access_token endpoint."""
    url = f"https://{domain}/admin/oauth/access_token"
    payload = urllib.parse.urlencode(form_params).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise ShopifyAPIError(f"OAuth token request failed ({exc.code}): {body}") from exc


def _persist_token_response(data: dict[str, Any]) -> str:
    """Save access_token, rotating refresh_token, and expiry timestamp to .env."""
    token = data.get("access_token", "")
    if not token:
        raise ShopifyAPIError(f"No access_token in OAuth response: {list(data.keys())}")
    set_env_value("SHOPIFY_ADMIN_TOKEN", token)
    if data.get("refresh_token"):
        set_env_value("SHOPIFY_REFRESH_TOKEN", data["refresh_token"])
    if data.get("expires_in"):
        expires_at = int(time.time()) + int(data["expires_in"])
        set_env_value("SHOPIFY_TOKEN_EXPIRES_AT", str(expires_at))
    return token


def refresh_admin_token(cfg: dict[str, str]) -> str:
    """Use rotating refresh_token to obtain and store a fresh expiring offline token."""
    if not (cfg["client_id"] and cfg["client_secret"] and cfg["refresh_token"]):
        raise ShopifyConfigError(
            "Missing SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET, or SHOPIFY_REFRESH_TOKEN for refresh"
        )
    data = _oauth_token_request(
        cfg["domain"],
        {
            "grant_type": "refresh_token",
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "refresh_token": cfg["refresh_token"],
        },
    )
    new_token = _persist_token_response(data)
    cfg["admin_token"] = new_token
    if data.get("refresh_token"):
        cfg["refresh_token"] = data["refresh_token"]
    if data.get("expires_in"):
        cfg["token_expires_at"] = str(int(time.time()) + int(data["expires_in"]))
    return new_token


def fetch_access_token(cfg: dict[str, str]) -> str:
    """Return a valid Admin API access token, auto-refreshing expiring offline tokens when needed."""
    if cfg["refresh_token"]:
        expires_at = 0.0
        if cfg["token_expires_at"]:
            try:
                expires_at = float(cfg["token_expires_at"])
            except ValueError:
                expires_at = 0.0
        if not cfg["admin_token"] or time.time() >= expires_at - 120:
            return refresh_admin_token(cfg)
        return cfg["admin_token"]

    if cfg["admin_token"]:
        return cfg["admin_token"]
    if not (cfg["client_id"] and cfg["client_secret"]):
        raise ShopifyConfigError(
            "Provide SHOPIFY_ADMIN_TOKEN or SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET in content/blogs/.env"
        )
    data = _oauth_token_request(
        cfg["domain"],
        {
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "grant_type": "client_credentials",
        },
    )
    token = data.get("access_token")
    if not token:
        raise ShopifyAPIError(f"No access_token in OAuth response: {list(data.keys())}")
    return token


def graphql_call(
    cfg: dict[str, str],
    token: str,
    query: str,
    variables: dict[str, Any] | None = None,
    _retried_refresh: bool = False,
) -> dict[str, Any]:
    """Execute a Shopify Admin GraphQL request with automatic 401 refresh-retry."""
    url = f"https://{cfg['domain']}/admin/api/{cfg['api_version']}/graphql.json"
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Shopify-Access-Token": token,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 401 and not _retried_refresh and cfg.get("refresh_token"):
            fresh_token = refresh_admin_token(cfg)
            return graphql_call(cfg, fresh_token, query, variables, _retried_refresh=True)
        err_body = exc.read().decode("utf-8", errors="replace")
        raise ShopifyAPIError(f"GraphQL HTTP {exc.code}: {err_body}") from exc

    if data.get("errors"):
        raise ShopifyAPIError(f"GraphQL errors: {json.dumps(data['errors'])}")
    return data.get("data", {})


def paginate_nodes(
    cfg: dict[str, str], token: str, root_field: str, node_fields: str
) -> list[dict[str, Any]]:
    """Paginate through a GraphQL connection."""
    query = f"""
    query($cursor: String) {{
      {root_field}(first: 100, after: $cursor) {{
        pageInfo {{ hasNextPage endCursor }}
        nodes {{ {node_fields} }}
      }}
    }}
    """
    nodes: list[dict[str, Any]] = []
    cursor: str | None = None
    while True:
        data = graphql_call(cfg, token, query, {"cursor": cursor})
        conn = data[root_field]
        nodes.extend(conn.get("nodes", []))
        page = conn.get("pageInfo", {})
        if not page.get("hasNextPage"):
            break
        cursor = page.get("endCursor")
    return nodes


def cmd_list_blogs() -> int:
    cfg = get_config()
    token = fetch_access_token(cfg)
    data = graphql_call(
        cfg,
        token,
        "query { blogs(first: 25) { nodes { id handle title } } shop { primaryDomain { url } } }",
    )
    print(f"Primary Domain: {data['shop']['primaryDomain']['url']}")
    for b in data["blogs"]["nodes"]:
        print(f"- {b['title']} | handle={b['handle']} | id={b['id']}")
    return 0


def cmd_list_collections() -> int:
    cfg = get_config()
    token = fetch_access_token(cfg)
    collections = paginate_nodes(cfg, token, "collections", "id handle title")
    products = paginate_nodes(cfg, token, "products", "id handle title")
    cache = {
        "source": "shopify_admin_graphql",
        "synced_at": datetime.now(IST).isoformat(),
        "collections": [{"handle": c["handle"], "title": c["title"], "id": c["id"]} for c in collections],
        "products": [{"handle": p["handle"], "title": p["title"], "id": p["id"]} for p in products],
    }
    COLLECTIONS_PATH.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
    print(f"Cached {len(collections)} collections and {len(products)} products to {COLLECTIONS_PATH}")
    for c in collections:
        print(f"- /collections/{c['handle']} ({c['title']})")
    return 0


def cmd_list_articles() -> int:
    cfg = get_config()
    token = fetch_access_token(cfg)
    articles = paginate_nodes(
        cfg,
        token,
        "articles",
        "id handle title isPublished publishedAt blog { id handle }",
    )
    print(f"Total articles: {len(articles)}")
    for a in articles:
        blog_handle = (a.get("blog") or {}).get("handle", "")
        print(
            f"- [{ 'PUBLISHED' if a.get('isPublished') else 'DRAFT' }] "
            f"/blogs/{blog_handle}/{a['handle']} | {a['title']} | {a['id']}"
        )
    return 0


def append_publish_log(entry: dict[str, Any], note: str = "") -> None:
    """Append a row/entry to content/blogs/publish-log.md."""
    ts = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
    if not PUBLISH_LOG_PATH.exists():
        PUBLISH_LOG_PATH.write_text(
            "# Timberkala Blog Publish Log\n\n"
            "| Timestamp | ID | Title | URL | Flags | Note |\n"
            "|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    flags_str = ", ".join(entry.get("flags", [])) or "-"
    url_str = entry.get("url") or "-"
    line = f"| {ts} | {entry['id']:02d} | {entry['title']} | {url_str} | {flags_str} | {note or 'published'} |\n"
    with PUBLISH_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(line)


def build_article_payload(entry: dict[str, Any], blog_id: str) -> dict[str, Any]:
    """Read HTML post + calendar metadata and build Shopify ArticleCreateInput."""
    file_path = REPO_ROOT / entry["file"]
    if not file_path.exists():
        raise FileNotFoundError(f"Post HTML file not found: {file_path}")
    raw_html = file_path.read_text(encoding="utf-8")
    meta, body_html, _ = parse_leading_comment(raw_html)

    slug = entry.get("slug") or meta.get("slug")
    title = entry.get("title")
    meta_title = meta.get("meta_title") or f"{title} | Timberkala"[:60]
    meta_desc = meta.get("meta_description") or ""
    excerpt = meta.get("excerpt") or ""

    if meta.get("tags"):
        tags = [t.strip() for t in meta["tags"].split(",") if t.strip()]
    else:
        tags = [entry["pillar"], entry["primary_keyword"]]

    return {
        "blogId": blog_id,
        "title": title,
        "handle": slug,
        "body": body_html,
        "summary": excerpt,
        "author": {"name": "Master Woodcraft Atelier"},
        "tags": tags,
        "isPublished": True,
        "metafields": [
            {
                "namespace": "global",
                "key": "title_tag",
                "type": "single_line_text_field",
                "value": meta_title,
            },
            {
                "namespace": "global",
                "key": "description_tag",
                "type": "single_line_text_field",
                "value": meta_desc,
            },
        ],
    }


ARTICLE_CREATE_MUTATION = """
mutation CreateTimberkalaArticle($article: ArticleCreateInput!) {
  articleCreate(article: $article) {
    article {
      id
      handle
      title
      isPublished
      blog {
        id
        handle
      }
    }
    userErrors {
      code
      field
      message
    }
  }
}
"""


def publish_entry(entry: dict[str, Any], calendar: dict[str, Any], dry_run: bool = False) -> int:
    """Publish a single calendar entry to Shopify (or print payload in --dry-run)."""
    env = load_env()
    blog_id = env.get("SHOPIFY_BLOG_ID", "").strip() or "gid://shopify/Blog/DRY_RUN_PLACEHOLDER"
    article_input = build_article_payload(entry, blog_id)

    if dry_run:
        preview = {
            "mutation": "articleCreate",
            "variables": {
                "article": {
                    **article_input,
                    "body": f"<HTML length={len(article_input['body'])} chars, preview={article_input['body'][:120]!r}...>",
                }
            },
        }
        print(json.dumps(preview, indent=2))
        return 0

    cfg = get_config()
    if not cfg["blog_id"]:
        raise ShopifyConfigError("SHOPIFY_BLOG_ID is not configured in content/blogs/.env")
    article_input["blogId"] = cfg["blog_id"]

    token = fetch_access_token(cfg)

    # Fetch primary domain & existing articles for idempotency
    shop_data = graphql_call(cfg, token, "query { shop { primaryDomain { url } } }")
    primary_url = shop_data["shop"]["primaryDomain"]["url"].rstrip("/")

    existing_articles = paginate_nodes(
        cfg, token, "articles", "id handle title isPublished blog { id handle }"
    )
    for art in existing_articles:
        if art.get("handle") == article_input["handle"]:
            blog_handle = (art.get("blog") or {}).get("handle") or calendar.get("blog_handle", "blogs")
            live_url = f"{primary_url}/blogs/{blog_handle}/{art['handle']}"
            entry["status"] = "published"
            entry["shopify_article_id"] = art["id"]
            entry["url"] = live_url
            save_calendar(calendar)
            append_publish_log(entry, note="idempotent_existing")
            print(f"Already published (idempotent): {live_url}")
            return 0

    result = graphql_call(
        cfg, token, ARTICLE_CREATE_MUTATION, {"article": article_input}
    )["articleCreate"]
    user_errors = result.get("userErrors") or []
    if user_errors:
        raise ShopifyAPIError(f"articleCreate userErrors: {json.dumps(user_errors)}")

    created = result["article"]
    blog_handle = (created.get("blog") or {}).get("handle") or calendar.get("blog_handle", "blogs")
    live_url = f"{primary_url}/blogs/{blog_handle}/{created['handle']}"

    entry["status"] = "published"
    entry["shopify_article_id"] = created["id"]
    entry["url"] = live_url
    save_calendar(calendar)
    append_publish_log(entry, note="created_and_published")
    print(f"Published: {live_url}")
    return 0


def cmd_publish(article_id: int, dry_run: bool) -> int:
    calendar = load_calendar()
    for entry in calendar["posts"]:
        if int(entry["id"]) == article_id:
            return publish_entry(entry, calendar, dry_run=dry_run)
    print(f"Calendar entry ID {article_id} not found.", file=sys.stderr)
    return 1


def cmd_publish_next(dry_run: bool) -> int:
    calendar = load_calendar()
    today_ist = datetime.now(IST).date().isoformat()
    posts = sorted(calendar["posts"], key=lambda p: (p["date"], int(p["id"])))

    # 1. Earliest approved post with date <= today
    for entry in posts:
        if entry["date"] <= today_ist and entry["status"] == "approved":
            return publish_entry(entry, calendar, dry_run=dry_run)

    # 2. Fallback: drafted post with date <= today that passes strict QA
    known_cols, known_prods = load_known_handles()
    for entry in posts:
        if entry["date"] <= today_ist and entry["status"] == "drafted":
            file_path = REPO_ROOT / entry["file"]
            passed, failures, _ = check_file(file_path, calendar, known_cols, known_prods)
            if not passed:
                print(
                    f"Drafted entry {entry['id']} ({file_path}) failed QA: {failures}",
                    file=sys.stderr,
                )
                return 2
            if "auto_published_unreviewed" not in entry["flags"]:
                entry["flags"].append("auto_published_unreviewed")
            return publish_entry(entry, calendar, dry_run=dry_run)

    # 3. Nothing approved or drafted for today or earlier
    print("NEEDS_DRAFT")
    return 3


def verify_shopify_hmac(params: dict[str, str], client_secret: str) -> bool:
    """Verify Shopify OAuth query HMAC-SHA256 signature."""
    provided = params.get("hmac", "")
    if not provided:
        return False
    pairs = [f"{k}={v}" for k, v in sorted(params.items()) if k != "hmac"]
    message = "&".join(pairs).encode("utf-8")
    digest = hmac_lib.new(client_secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
    return hmac_lib.compare_digest(digest, provided)


def cmd_authorize(port: int) -> int:
    """Run one-time local OAuth authorization-code install server."""
    cfg = get_config()
    if not (cfg["client_id"] and cfg["client_secret"]):
        raise ShopifyConfigError(
            "SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET must be set in content/blogs/.env"
        )

    shop = cfg["domain"]
    client_id = cfg["client_id"]
    client_secret = cfg["client_secret"]
    state = secrets.token_urlsafe(24)
    redirect_uri = f"http://localhost:{port}/callback"
    authorize_url = (
        f"https://{shop}/admin/oauth/authorize?"
        + urllib.parse.urlencode(
            {
                "client_id": client_id,
                "scope": "read_products,read_content,write_content",
                "redirect_uri": redirect_uri,
                "state": state,
            }
        )
    )
    print(authorize_url, flush=True)

    done_event = threading.Event()
    result_box: dict[str, Any] = {"ok": False}

    class OAuthHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_text(self, code: int, body: str, content_type: str = "text/plain; charset=utf-8") -> None:
            raw = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            raw_qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            params = {k: vals[0] for k, vals in raw_qs.items()}

            if parsed.path == "/":
                if params.get("shop") != shop or not verify_shopify_hmac(params, client_secret):
                    self._send_text(400, "Invalid shop or HMAC signature.")
                    return
                self.send_response(302)
                self.send_header("Location", authorize_url)
                self.end_headers()
                return

            if parsed.path == "/callback":
                if (
                    params.get("state") != state
                    or params.get("shop") != shop
                    or not verify_shopify_hmac(params, client_secret)
                    or not params.get("code")
                ):
                    self._send_text(400, "OAuth verification failed (state, shop, HMAC, or code).")
                    return

                try:
                    data = _oauth_token_request(
                        shop,
                        {
                            "client_id": client_id,
                            "client_secret": client_secret,
                            "code": params["code"],
                            "expiring": "1",
                        },
                    )
                    _persist_token_response(data)
                except ShopifyAPIError as exc:
                    self._send_text(500, str(exc))
                    return

                scopes = data.get("scope", "")
                expires_in = data.get("expires_in", "")
                print(f"AUTHORIZED scopes={scopes} expires_in={expires_in}", flush=True)
                self._send_text(
                    200,
                    "<html><body><h2>Timberkala publisher authorized – you can close this tab.</h2></body></html>",
                    content_type="text/html; charset=utf-8",
                )
                result_box["ok"] = True
                done_event.set()
                return

            self._send_text(404, "Not found")

    server = http.server.HTTPServer(("127.0.0.1", port), OAuthHandler)
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()
    try:
        completed = done_event.wait(timeout=900)
    finally:
        server.shutdown()
        server.server_close()

    if not completed or not result_box["ok"]:
        print("Authorization timed out after 15 minutes.", file=sys.stderr)
        return 1
    return 0


def cmd_migrate_token() -> int:
    """Exchange a non-expiring offline token for an expiring offline token + refresh_token."""
    cfg = get_config()
    if not (cfg["client_id"] and cfg["client_secret"] and cfg["admin_token"]):
        raise ShopifyConfigError(
            "SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET, and SHOPIFY_ADMIN_TOKEN are required in content/blogs/.env"
        )
    data = _oauth_token_request(
        cfg["domain"],
        {
            "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "subject_token": cfg["admin_token"],
            "subject_token_type": "urn:shopify:params:oauth:token-type:offline-access-token",
            "requested_token_type": "urn:shopify:params:oauth:token-type:offline-access-token",
            "expiring": "1",
        },
    )
    _persist_token_response(data)
    print(
        f"MIGRATED scopes={data.get('scope', '')} expires_in={data.get('expires_in', '')}",
        flush=True,
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Timberkala Shopify Blog CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-blogs", help="List Shopify blogs and IDs")
    sub.add_parser("list-collections", help="Fetch and cache all Shopify collection/product handles")
    sub.add_parser("list-articles", help="List existing Shopify blog articles")
    sub.add_parser("migrate-token", help="Migrate non-expiring token to expiring offline token + refresh_token")

    p_auth = sub.add_parser("authorize", help="Run one-time OAuth callback server to store expiring SHOPIFY_ADMIN_TOKEN")
    p_auth.add_argument("--port", type=int, default=3456, help="Localhost callback port (default: 3456)")

    p_pub = sub.add_parser("publish", help="Publish a specific calendar ID")
    p_pub.add_argument("id", type=int, help="Calendar entry ID")
    p_pub.add_argument("--dry-run", action="store_true", help="Print GraphQL payload without calling Shopify")

    p_next = sub.add_parser("publish-next", help="Publish the next due approved or QA-passing drafted entry")
    p_next.add_argument("--dry-run", action="store_true", help="Print GraphQL payload without calling Shopify")

    args = parser.parse_args()
    try:
        if args.command == "list-blogs":
            return cmd_list_blogs()
        if args.command == "list-collections":
            return cmd_list_collections()
        if args.command == "list-articles":
            return cmd_list_articles()
        if args.command == "migrate-token":
            return cmd_migrate_token()
        if args.command == "authorize":
            return cmd_authorize(args.port)
        if args.command == "publish":
            return cmd_publish(args.id, dry_run=args.dry_run)
        if args.command == "publish-next":
            return cmd_publish_next(dry_run=args.dry_run)
    except (ShopifyConfigError, ShopifyAPIError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
