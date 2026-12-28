#!/usr/bin/env python3
"""Post-process the mirrored Orlando site: canonicals, leftover links, assets."""

from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ORIGIN = "https://www.rovirapmorlando.com"

OLD = {
    "services/property-management": "orlando-property-management",
    "services/leasing-services": "marketing",
    "services/coaching-and-consulting-services": "coaching-and-consulting",
    "team/about-us": "about",
    "faq": "owner-faq",
    "miami-property-management": "orlando-property-management",
    "resources/videos": "video-library",
}


FILE_EXT_RE = re.compile(r"\.[A-Za-z0-9]{1,8}$")


def page_path(file: Path) -> str:
    rel = file.relative_to(SITE).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("/index.html")]
    return "/" + rel


def live_page_url(path: str) -> str:
    """Return the GitHub Pages URL that serves this path with HTTP 200."""
    if path in ("/", "/index", ""):
        return ORIGIN + "/"
    last = path.rstrip("/").rsplit("/", 1)[-1]
    if FILE_EXT_RE.search(last):
        return ORIGIN + path
    return ORIGIN + path.rstrip("/") + "/"


def with_trailing_slash(url: str) -> str:
    if not url.startswith(ORIGIN):
        return url
    parsed = urlparse(url)
    if parsed.query or parsed.fragment:
        return url
    path = parsed.path or ""
    if path in ("", "/"):
        return url
    if path.endswith("/"):
        return url
    last = path.rsplit("/", 1)[-1]
    if FILE_EXT_RE.search(last):
        return url
    return url + "/"


def existing_canonical(text: str) -> str | None:
    match = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"', text)
    if match:
        return match.group(1)
    match = re.search(r'<link[^>]*href="([^"]+)"[^>]*rel="canonical"', text)
    return match.group(1) if match else None


def canonical_for(file: Path, text: str) -> str:
    path = page_path(file)
    current = live_page_url(path)
    existing = existing_canonical(text)
    if not existing:
        return current
    existing_path = urlparse(existing).path.rstrip("/") or "/"
    if existing_path == "/index":
        existing_path = "/"
    current_path = path.rstrip("/") or "/"
    if current_path == "/index":
        current_path = "/"
    # Keep redirect/alias canonicals that already point at a different page.
    if existing_path != current_path:
        return with_trailing_slash(existing)
    return current


def prefix_for(path: str) -> str:
    if path in ("/", ""):
        return ""
    return "../" * len([p for p in path.strip("/").split("/") if p])


def blog_slugs() -> set[str]:
    blog = SITE / "blog"
    return {p.name for p in blog.iterdir() if p.is_dir() and p.name not in {"author", "page"}}


def resolve_blog_slug(slug: str, slugs: set[str]) -> str | None:
    slug = unquote(html.unescape(slug)).strip("/")
    candidates = [slug, slug.lstrip("-"), "-" + slug.lstrip("-")]
    for cand in candidates:
        if cand in slugs:
            return cand
    # fuzzy: slug contained in an existing post
    for existing in slugs:
        if slug.lstrip("-") in existing or existing.lstrip("-") in slug:
            return existing
    return None


def rewrite_href(href: str, path: str, slugs: set[str]) -> str:
    if not href:
        return href
    raw = href
    frag = ""
    if "#" in raw and not raw.startswith("http"):
        raw, frag_part = raw.split("#", 1)
        frag = "#" + frag_part
    if "icons.svg" in raw:
        icon_frag = ""
        if "#" in href:
            icon_frag = "#" + href.split("#", 1)[1]
        return prefix_for(path) + "images/icons.svg" + icon_frag
    uuid = re.search(r"(?:\.\./)*blog/[0-9a-f-]{36}/([^/?#]+)/?", raw)
    if uuid:
        slug = resolve_blog_slug(uuid.group(1), slugs)
        target = f"blog/{slug}" if slug else "blog"
        return prefix_for(path) + target + "/" + frag
    for old, new in OLD.items():
        if re.search(rf"(?:^|/){re.escape(old)}/?$", raw.rstrip("/")) or raw.rstrip("/").endswith(old):
            return prefix_for(path) + new + "/" + frag
    if raw.endswith("css/amp.css") or raw.endswith("css/amp.css/"):
        return prefix_for(path) + "css/amp.css"
    return href


def local_image(url: str, path: str) -> str:
    if "rovirapmorlando.com/images/" not in url and not url.startswith("/images/"):
        return url
    name = url.split("/images/")[-1].split("?")[0]
    if "logo" in name:
        return prefix_for(path) + "img/logo.webp"
    if "social-sharing" in name:
        return prefix_for(path) + "img/social-sharing.jpg"
    return prefix_for(path) + "img/photos/hero-living.webp"


def fix_file(file: Path, slugs: set[str]) -> None:
    path = page_path(file)
    text = file.read_text(encoding="utf-8", errors="replace")
    canon = canonical_for(file, text)
    text = re.sub(
        r'(<link[^>]*rel="canonical"[^>]*href=")[^"]+(")',
        rf"\1{canon}\2",
        text,
        count=1,
    )
    text = re.sub(
        r'(<link[^>]*href=")[^"]+("[^>]*rel="canonical")',
        rf"\1{canon}\2",
        text,
        count=1,
    )
    text = re.sub(
        r'(property="og:url"[^>]*content=")[^"]+(")',
        rf"\1{canon}\2",
        text,
    )
    text = re.sub(
        r'(content=")[^"]+("[^>]*property="og:url")',
        rf"\1{canon}\2",
        text,
    )
    text = re.sub(
        r'(property="twitter:url"[^>]*content=")[^"]+(")',
        rf"\1{canon}\2",
        text,
    )
    text = re.sub(
        r'(content=")[^"]+("[^>]*property="twitter:url")',
        rf"\1{canon}\2",
        text,
    )
    text = re.sub(
        r'("url"\s*:\s*")(https://www\.rovirapmorlando\.com[^"]*)(")',
        lambda m: m.group(1) + with_trailing_slash(m.group(2)) + m.group(3),
        text,
    )

    def repl_attr(match):
        attr, quote, value = match.group(1), match.group(2), match.group(3)
        if attr in {"href", "xlink:href", "src"}:
            value = rewrite_href(value, path, slugs)
        if attr in {"content", "href", "src"} and ("/images/" in value or "rovirapmorlando.com/images/" in value):
            if attr == "content" or value.endswith((".webp", ".jpg", ".jpeg", ".png", ".gif")):
                value = local_image(value, path)
        return f"{attr}={quote}{value}{quote}"

    text = re.sub(r'\b(href|xlink:href|src|content)=([\'"])(.*?)\2', repl_attr, text)
    # leftover listing widget assets
    text = re.sub(r'<script[^>]+(?:fancyapps|mapbox|addtoany)[^>]*>\s*</script>', "", text)
    text = re.sub(r'<link[^>]+(?:fancyapps|mapbox)[^>]*>', "", text)
    file.write_text(text, encoding="utf-8")


def main() -> None:
    slugs = blog_slugs()
    # amp.css from live if present, else a stub that keeps layout from breaking
    amp = SITE / "css" / "amp.css"
    if not amp.exists():
        amp.write_text("/* AMP helpers for the rental analysis flow. */\n.amp-step-2 { padding-top: 40px; }\n", encoding="utf-8")
    for file in SITE.rglob("*.html"):
        fix_file(file, slugs)
    print("fixed", len(list(SITE.rglob("*.html"))), "pages")


if __name__ == "__main__":
    main()
