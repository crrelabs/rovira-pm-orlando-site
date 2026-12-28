#!/usr/bin/env python3
"""Mirror rovirapmorlando.com as a static GitHub Pages site."""

from __future__ import annotations

import html as html_lib
import os
import re
import shutil
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from bs4 import BeautifulSoup, Comment
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"
SRC_IMG = ROOT / "src" / "img"
MIRROR = Path("/tmp/orlando-mirror")
CACHE = Path("/tmp/orlando-rendered")
ORIGIN = "https://www.rovirapmorlando.com"
SKIP = {"/test", "/pw-test"}
NOINDEX = {"/services-step-2", "/success", "/amp-success"}
MAINT = "https://rovirapm.managebuilding.com/Resident/portal/requests/new/maintenance-request?fromDashboard=true"
RENTALS = "https://rentengine.io/listings?accounts=a7d5d555-bf06-4653-bc96-1dca0d178a78&embed=true&utm_source=website_widget"
GA4 = "G-6S3J1YM1YL"
PHONE = "(407) 483-4444"

RETARGET = {
    "/sellers": "/contact",
    "/buyers": "/contact",
    "/closing": "/contact",
    "/choosing-an-agent": "/contact",
    "/starting-your-search": "/contact",
    "/inspections-and-appraisals": "/contact",
    "/orlando-homes-for-sale": "/orlando-homes-for-rent",
    "/guarantees": "/pricing",
    "/advanced-marketing-platform": "/pricing",
}

OWNED = (
    ("carlos-rovira", "img/team/carlos-rovira.webp"),
    ("isabel-rovira", "img/team/isabel-rovira.webp"),
    ("jennifer-lawson", "img/team/jennifer-lawson.webp"),
    ("joclynn-feito", "img/team/joclynn-feito.webp"),
    ("rovira-logo", "img/mark.png"),
    ("logo.webp", "img/logo.webp"),
    ("favicon", "img/favicon.png"),
    ("social-sharing", "img/social-sharing.jpg"),
    ("icons.svg", "images/icons.svg"),
)

STAR = (
    '<svg class="review-star" viewBox="0 0 24 24" aria-hidden="true">'
    '<path fill="#e0b423" d="M12 2.4l2.7 6.4 6.9.6-5.2 4.6 1.6 6.8L12 17.8 5.999 20.8l1.6-6.8L2.4 9.4l6.9-.6z"/>'
    "</svg>"
)
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002700-\U000027BF"
    "\U00002600-\U000026FF"
    "\U0000FE00-\U0000FE0F"
    "\U0001F1E6-\U0001F1FF"
    "\U0000200D"
    "\U000020E3"
    "]+",
    flags=re.UNICODE,
)
PMW_RE = re.compile(
    r"Property Manager Websites|propertymanagerwebsites|Rentvine|\bPMW\b",
    re.I,
)


def prefix_for(path: str) -> str:
    if path in ("/", ""):
        return ""
    return "../" * len([p for p in path.strip("/").split("/") if p])


def local_href(page: str, target: str) -> str:
    if target in ("", "/"):
        return prefix_for(page) + "index.html"
    return prefix_for(page) + target.strip("/") + "/"


def category(blob: str) -> str:
    blob = blob.lower()
    rules = [
        ("banner", "img/photos/hero-living.webp"),
        ("hero", "img/photos/hero-living.webp"),
        ("orlando-property-managers", "img/photos/city.webp"),
        ("skyline", "img/photos/skyline.webp"),
        ("miami-beach", "img/photos/palms.webp"),
        ("pool", "img/photos/pool.webp"),
        ("palm", "img/photos/palms.webp"),
        ("key", "img/photos/keys.webp"),
        ("lock", "img/photos/keys.webp"),
        ("handshake", "img/photos/handshake.webp"),
        ("maintenance", "img/photos/maintenance.webp"),
        ("tool", "img/photos/tools.webp"),
        ("worker", "img/photos/maintenance.webp"),
        ("screwdriver", "img/photos/tools.webp"),
        ("roof", "img/photos/suburban.webp"),
        ("lease", "img/photos/documents.webp"),
        ("document", "img/photos/documents.webp"),
        ("legal", "img/photos/documents.webp"),
        ("contract", "img/photos/documents.webp"),
        ("calculator", "img/photos/calculator.webp"),
        ("account", "img/photos/calculator.webp"),
        ("finance", "img/photos/calculator.webp"),
        ("laptop", "img/photos/desk-laptop.webp"),
        ("computer", "img/photos/desk-laptop.webp"),
        ("meeting", "img/photos/meeting.webp"),
        ("consult", "img/photos/meeting.webp"),
        ("coach", "img/photos/meeting.webp"),
        ("kitchen", "img/photos/kitchen.webp"),
        ("apartment", "img/photos/apartment.webp"),
        ("condo", "img/photos/apartment.webp"),
        ("tenant", "img/photos/apartment.webp"),
        ("living", "img/photos/living-room.webp"),
        ("house", "img/photos/house-exterior.webp"),
        ("home", "img/photos/suburban.webp"),
        ("property-management", "img/photos/suburban.webp"),
        ("kissimmee", "img/photos/suburban.webp"),
        ("apopka", "img/photos/house-exterior.webp"),
        ("oviedo", "img/photos/suburban.webp"),
        ("sanford", "img/photos/house-exterior.webp"),
        ("winter", "img/photos/suburban.webp"),
        ("altamonte", "img/photos/city.webp"),
        ("orlando", "img/photos/city.webp"),
        ("secondary-banner", "img/photos/hero-living.webp"),
        ("owners", "img/photos/house-exterior.webp"),
        ("marketing", "img/photos/living-room.webp"),
        ("screening", "img/photos/documents.webp"),
        ("rent-collection", "img/photos/desk-laptop.webp"),
        ("eviction", "img/photos/documents.webp"),
        ("referrals", "img/photos/handshake.webp"),
        ("amp-", "img/photos/house-exterior.webp"),
        ("placeholder", "img/mark.png"),
        ("harbor", "img/photos/palms.webp"),
        ("dog", "img/photos/suburban.webp"),
        ("plant", "img/photos/living-room.webp"),
        ("eco", "img/photos/palms.webp"),
    ]
    for needle, key in rules:
        if needle in blob:
            return key
    return "img/photos/house-exterior.webp"


def map_image(src: str, page: str) -> str:
    if not src or src.startswith("data:"):
        return src
    raw = unquote(src)
    low = raw.lower()
    name = os.path.basename(urlparse(raw).path).lower()
    if "icons.svg" in low:
        frag = ""
        if "#" in raw:
            frag = "#" + raw.split("#", 1)[1]
        return prefix_for(page) + "images/icons.svg" + frag
    for needle, key in OWNED:
        if needle in name or needle in low:
            return prefix_for(page) + key
    if "logo" in name:
        return prefix_for(page) + "img/logo.webp"
    return prefix_for(page) + category(f"{page} {raw}")


def rewrite_query_path(path: str, query: str) -> str:
    qs = parse_qs(query)
    pg = (qs.get("pg") or qs.get("page") or [""])[0]
    if path.rstrip("/") == "/blog" and pg and pg != "1":
        return f"/blog/page/{pg}"
    if path.rstrip("/") == "/blog/author/rovira-properties-group" and pg and pg != "1":
        return f"/blog/author/rovira-properties-group/page/{pg}"
    return path


def rewrite_url(url: str, page: str) -> str:
    if not url:
        return url
    raw = url.strip()
    low = raw.lower()
    if low.startswith(("tel:", "mailto:", "sms:", "javascript:", "#")):
        return raw
    if "propertymeld.com" in low:
        return MAINT
    path = raw
    for host in (
        ORIGIN,
        "https://rovirapmorlando.com",
        "http://www.rovirapmorlando.com",
        "http://rovirapmorlando.com",
    ):
        if path.startswith(host):
            path = path[len(host) :] or "/"
            break
    if path.startswith("//"):
        return raw
    if not path.startswith("/") and not path.startswith("?"):
        return raw
    frag = ""
    query = ""
    if "#" in path:
        path, frag = path.split("#", 1)
        frag = "#" + frag
    if "?" in path:
        path, query = path.split("?", 1)
    if path.startswith("?"):
        query = path[1:]
        path = page if page != "/" else "/blog"
    if path.startswith("/images/") or path.startswith("/img/"):
        return map_image(path, page)
    clean = path.rstrip("/") or "/"
    if clean == "/index":
        clean = "/"
    clean = rewrite_query_path(clean, query)
    if clean in SKIP:
        return local_href(page, "/")
    if clean in RETARGET:
        clean = RETARGET[clean]
    if clean in ("/", "/index"):
        return local_href(page, "/") + frag
    return local_href(page, clean) + frag


def strip_emoji(text: str) -> str:
    return EMOJI_RE.sub("", text)


def sitemap_paths() -> list[str]:
    import urllib.request

    req = urllib.request.Request(ORIGIN + "/sitemap.xml", headers={"User-Agent": "Mozilla/5.0"})
    text = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    paths = []
    for loc in re.findall(r"<loc>\s*(.*?)\s*</loc>", text):
        path = urlparse(loc).path.rstrip("/") or "/"
        if path == "/index":
            path = "/"
        if path not in SKIP and path not in paths:
            paths.append(path)
    if "/" not in paths:
        paths.insert(0, "/")
    extras = ["/blog/author/rovira-properties-group"]
    for n in range(2, 15):
        extras.append(f"/blog/page/{n}")
        extras.append(f"/blog/author/rovira-properties-group/page/{n}")
    for path in extras:
        if path not in paths:
            paths.append(path)
    return paths


def live_url(path: str) -> str:
    if path == "/":
        return ORIGIN + "/"
    if path.startswith("/blog/page/"):
        return ORIGIN + "/blog?pg=" + path.rsplit("/", 1)[-1]
    if path.startswith("/blog/author/rovira-properties-group/page/"):
        return ORIGIN + "/blog/author/rovira-properties-group?pg=" + path.rsplit("/", 1)[-1]
    return ORIGIN + path


def cache_name(path: str) -> Path:
    safe = "home" if path == "/" else path.strip("/").replace("/", "__")
    return CACHE / f"{safe}.html"


def render_all(paths: list[str]) -> dict[str, str]:
    CACHE.mkdir(parents=True, exist_ok=True)
    rendered = {}
    missing = []
    for path in paths:
        cached = cache_name(path)
        if cached.exists() and cached.stat().st_size > 500:
            rendered[path] = cached.read_text(encoding="utf-8", errors="replace")
        else:
            missing.append(path)
    if not missing:
        print("cache hit", len(rendered), flush=True)
        return rendered
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for path in missing:
            url = live_url(path)
            last = None
            for _ in range(2):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    try:
                        page.wait_for_load_state("networkidle", timeout=15000)
                    except Exception:
                        pass
                    if page.locator("[data-ion='form'], [data-ion='amp']").count():
                        try:
                            page.wait_for_selector("form", timeout=8000)
                        except Exception:
                            pass
                    page.wait_for_timeout(800)
                    html = page.content()
                    cache_name(path).write_text(html, encoding="utf-8")
                    rendered[path] = html
                    last = None
                    break
                except Exception as exc:  # noqa: BLE001
                    last = exc
            if last:
                raise RuntimeError(f"{path}: {last}")
            print("rendered", path, flush=True)
        browser.close()
    return rendered


def review_cards(soup: BeautifulSoup) -> None:
    containers = soup.select("#testimonial-scroller, .unwrap-testimonials")
    seen = set()
    for container in containers:
        if id(container) in seen:
            continue
        quotes = container.select("blockquote")
        if not quotes:
            continue
        grid = soup.new_tag("div")
        grid["class"] = "review-grid"
        for quote in quotes:
            body = quote.select_one("[itemprop='reviewBody']") or quote.find("p")
            author = quote.select_one("footer [itemprop='name']")
            text = strip_emoji((body.get_text(" ", strip=True) if body else quote.get_text(" ", strip=True)))
            name = strip_emoji(author.get_text(" ", strip=True) if author else "")
            if not text:
                continue
            article = soup.new_tag("article")
            article["class"] = "review-card"
            stars = soup.new_tag("div")
            stars["class"] = "review-stars"
            stars["aria-label"] = "5 stars"
            stars.append(BeautifulSoup(STAR * 5, "lxml"))
            quote_wrap = soup.new_tag("div")
            quote_wrap["class"] = "review-card__quote"
            for para in [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()] or [text]:
                p = soup.new_tag("p")
                p.string = para
                quote_wrap.append(p)
            author_p = soup.new_tag("p")
            author_p["class"] = "review-card__author"
            author_p.string = name
            article.append(stars)
            article.append(quote_wrap)
            article.append(author_p)
            grid.append(article)
        target = container
        if container.get("id") == "testimonial-scroller" and container.parent and "unwrap-testimonials" in (container.parent.get("class") or []):
            target = container.parent
        target.replace_with(grid)
        seen.add(id(container))


def form_name_for(form) -> str:
    existing = form.get("data-form-name")
    if existing:
        return existing
    fid = form.get("id") or ""
    parent = form.find_parent(attrs={"data-name": True})
    data_name = (parent.get("data-name") if parent else "") or ""
    if fid == "form__services" or data_name == "services":
        return "Owner Inquiry"
    if fid == "form__contact" or data_name == "contact":
        return "Renter Inquiry"
    if fid == "form__vendor" or data_name == "vendor":
        return "Vendor Contact"
    if fid == "form__agent-referral" or data_name == "agent-referral":
        return "Agent Referral"
    if form.find_parent(class_="calc-form") or form.get("name") == "mortgage-calculator" or data_name == "mortgage-calculator":
        return "Mortgage Calculator"
    if form.get("data-analysis-step") or "analysis" in (form.get("class") or []):
        return "Free Rental Analysis"
    return "Website Form"


def clean(html: str, path: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()
    for tag in soup.find_all(["script", "noscript"]):
        src = tag.get("src") or ""
        text = tag.string or ""
        drop = (
            tag.name == "noscript"
            or "ion-app" in src
            or "recaptcha" in src
            or "googletagmanager" in src
            or "google-analytics" in src
            or "maps.googleapis.com" in src
            or "AIza" in src
            or "GTM-" in text
            or "gtag(" in text
            or "html5shiv" in src
            or "respond.min" in src
            or "svg4everybody" in src
            or "object-fit-images" in src
            or "ie11CustomProperties" in src
            or "lazysizes" in src
            or "polyfill" in src
            or "jquery" in src
            or "bootstrap" in src
            or "scrollfire" in src
            or "master-v3" in src
            or "knockout" in src
            or "mortgage-calculator" in src
            or "nesthub.com" in src
        )
        if drop:
            tag.decompose()
    for link in soup.find_all("link"):
        href = link.get("href") or ""
        if "ion-app.min.css" in href:
            link["href"] = prefix_for(path) + "css/ion-app.min.css"
        elif "bootstrap" in href and ".css" in href:
            link["href"] = prefix_for(path) + "css/bootstrap.min.css"
        elif "animate" in href:
            link["href"] = prefix_for(path) + "css/animate-v2.min.css"
        elif "styles.css" in href:
            link["href"] = prefix_for(path) + "css/styles.css"
        elif "mortgage-calculator.css" in href:
            link["href"] = prefix_for(path) + "css/mortgage-calculator.css"
        elif "simplyscroll" in href:
            link["href"] = prefix_for(path) + "css/jquery.simplyscroll.min.css"
        elif "nhw-standard" in href:
            link["href"] = prefix_for(path) + "css/nhw-standard.css"
        elif "favicon" in href:
            link["href"] = prefix_for(path) + "img/favicon.png"
        elif href.startswith("/") or ORIGIN in href:
            link["href"] = rewrite_url(href, path)
    for tag in soup.find_all(True):
        if tag.has_attr("data-src") and tag.name in ("img", "iframe", "source"):
            if not tag.get("src"):
                tag["src"] = tag["data-src"]
        if tag.has_attr("data-bg") and not tag.get("style"):
            tag["style"] = "background-image:url('" + tag["data-bg"] + "')"
        if tag.name == "img":
            src = tag.get("src") or tag.get("data-src") or ""
            tag["src"] = map_image(src, path)
            for attr in ("srcset", "data-src", "data-srcset"):
                if tag.has_attr(attr):
                    del tag[attr]
            classes = tag.get("class") or []
            tag["class"] = [c for c in classes if c not in ("lazyload", "lazyloading")]
        if tag.name == "iframe":
            src = tag.get("src") or tag.get("data-src") or ""
            if "key=" in src or "maps.googleapis.com" in src:
                tag.decompose()
                continue
            if "googletagmanager.com/ns.html" in src:
                tag.decompose()
                continue
            if "google.com/maps" in src:
                tag["src"] = src
                if tag.has_attr("data-src"):
                    del tag["data-src"]
            elif "youtube.com" in src or "youtu.be" in src:
                tag["src"] = src.split("?")[0] if "youtube.com/embed/" in src else src
        if tag.name == "object" and tag.get("data"):
            tag["data"] = map_image(tag["data"], path)
        if tag.has_attr("style") and "url(" in tag["style"]:
            tag["style"] = re.sub(
                r"url\((['\"]?)([^)'\"]+)\1\)",
                lambda m: "url('" + map_image(m.group(2), path) + "')"
                if not m.group(2).startswith("data:")
                else m.group(0),
                tag["style"],
            )
        if tag.name == "a" and tag.get("href"):
            href = tag["href"]
            if "resident/portal/login" in href and "maintenance" in path:
                tag["href"] = MAINT
            else:
                tag["href"] = rewrite_url(href, path)
        if tag.name == "form":
            if tag.find(attrs={"name": "q"}):
                tag["action"] = rewrite_url("/blog", path)
            else:
                tag["data-rovira-form"] = "1"
                tag["action"] = "#"
                tag["method"] = "post"
                tag["data-form-name"] = form_name_for(tag)
        if tag.has_attr("onclick") and "ION_" in (tag.get("onclick") or ""):
            del tag["onclick"]
    widget = soup.select_one("[data-ion='listing-widget'], #nh-props")
    if widget and path == "/orlando-homes-for-rent":
        frame = soup.new_tag("iframe")
        frame["id"] = "rentengine-listings"
        frame["class"] = "rentengine-rentals"
        frame["title"] = "Rovira Property Management rental listings"
        frame["src"] = RENTALS
        frame["style"] = "width:100%;border:0;display:block;min-height:900px"
        frame["loading"] = "lazy"
        script = soup.new_tag("script")
        script.string = (
            'window.addEventListener("message", function (e) {'
            'if (e.origin !== "https://rentengine.io") return;'
            'if (e.data && e.data.type === "IFRAME_HEIGHT_UPDATE" && e.data.height) {'
            'var el = document.getElementById("rentengine-listings");'
            "if (!el) return;"
            'el.style.height = Math.max(e.data.height, 600) + "px";'
            'if (e.data.scrollToTop) el.scrollIntoView({ behavior: "smooth" });'
            "}});"
        )
        widget.replace_with(frame)
        frame.insert_after(script)
    review_cards(soup)
    # drop leftover listing widget chrome
    for leftover in soup.select(".nhw-modal, #nhjw-prop-list-view-modal"):
        leftover.decompose()
    head = soup.head
    if head:
        ga = BeautifulSoup(
            "<!-- Google tag (gtag.js) -->"
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
            "<script>"
            "window.dataLayer = window.dataLayer || [];"
            "function gtag(){dataLayer.push(arguments);}"
            "gtag('js', new Date());"
            f"gtag('config', '{GA4}');"
            "</script>",
            "html.parser",
        )
        head.append(ga)
        if path in NOINDEX:
            robots = soup.new_tag("meta")
            robots["name"] = "robots"
            robots["content"] = "noindex"
            head.append(robots)
        mirror = soup.new_tag("link", rel="stylesheet", href=prefix_for(path) + "css/mirror.css")
        head.append(mirror)
        if path == "/mortgage-calculator":
            head.append(soup.new_tag("link", rel="stylesheet", href=prefix_for(path) + "css/mortgage-calculator.css"))
    body = soup.body
    if body:
        scripts = [
            "js/jquery.min.js",
            "js/bootstrap.bundle.min.js",
            "js/jquery.scrollfire.min.js",
            "js/jquery.simplyscroll.min.js",
            "js/master-v3.js",
            "assets/config.js",
            "assets/forms.js",
        ]
        if path == "/mortgage-calculator":
            scripts.insert(-2, "js/mortgage-calculator.js")
        for src in scripts:
            body.append(soup.new_tag("script", src=prefix_for(path) + src))
    html_out = str(soup)
    html_out = re.sub(
        r'Property Manager Website powered by\s*<a href="https?://(?:www\.)?propertymanagerwebsites\.com/?">PMW</a>',
        'Website by <a href="https://crrelabs.com/">CRRE Labs LLC</a>',
        html_out,
        flags=re.I,
    )
    html_out = html_out.replace("Property Manager Website powered by PMW", 'Website by <a href="https://crrelabs.com/">CRRE Labs LLC</a>')
    html_out = PMW_RE.sub("", html_out)
    html_out = html_out.replace("propertymeld.com", "rovirapm.managebuilding.com")
    return strip_emoji(html_out)


def replace_team(our_html: str, about_html: str) -> str:
    our = BeautifulSoup(our_html, "lxml")
    about = BeautifulSoup(about_html, "lxml")
    src_team = about.select_one(".team")
    dst_team = our.select_one(".team")
    if src_team and dst_team:
        dst_team.replace_with(BeautifulSoup(str(src_team), "lxml").select_one(".team"))
    text = str(our)
    if "Jane Smith" in text or "John Doe" in text:
        raise SystemExit("sample team text still present")
    return str(our)


def write_page(path: str, html: str) -> None:
    dest = OUT / "index.html" if path == "/" else OUT / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")


def patch_master(js: str) -> str:
    js = js.replace(
        'window._lload("https://cdnjs.cloudflare.com/ajax/libs/jquery-simplyscroll/2.1.1/jquery.simplyscroll.min.js"',
        'window._lload((document.querySelector(\'script[src*="js/master-v3.js"]\')||{src:""}).src.replace(/js\\/master-v3\\.js.*$/,"")+"js/jquery.simplyscroll.min.js"',
    )
    js = js.replace(
        'href="/privacy-policy"',
        'href=""+((document.querySelector(\'script[src*="js/master-v3.js"]\')||{src:""}).src.replace(/js\\/master-v3\\.js.*$/,"")+"privacy-policy/")+"',
    )
    return js


def copy_assets() -> None:
    keep_forms = (ROOT / "site" / "assets" / "forms.js").read_text(encoding="utf-8")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC_IMG, OUT / "img")
    (OUT / "images").mkdir()
    shutil.copy(SRC_IMG / "icons.svg", OUT / "images" / "icons.svg")
    (OUT / "css").mkdir()
    (OUT / "js").mkdir()
    (OUT / "assets").mkdir()
    for name in (
        "ion-app.min.css",
        "bootstrap.min.css",
        "animate-v2.min.css",
        "styles.css",
        "mortgage-calculator.css",
        "jquery.simplyscroll.min.css",
        "nhw-standard.css",
    ):
        src = MIRROR / "css" / name
        if src.exists():
            shutil.copy(src, OUT / "css" / name)
    css = (OUT / "css" / "styles.css").read_text(encoding="utf-8", errors="replace")
    css = css.replace("/images/banner-1-sm.webp", "../img/photos/hero-living.webp")
    css = css.replace("/images/banner-1.webp", "../img/photos/hero-living.webp")
    css = css.replace("/images/guarantee-badge.webp", "../img/logo.webp")
    css = re.sub(
        r"url\((['\"]?)(/images/[^)'\"]+)\1\)",
        lambda m: "url('../" + category(m.group(2)) + "')",
        css,
    )
    (OUT / "css" / "styles.css").write_text(css, encoding="utf-8")
    for name in (
        "jquery.min.js",
        "bootstrap.bundle.min.js",
        "jquery.scrollfire.min.js",
        "jquery.simplyscroll.min.js",
        "master-v3.js",
    ):
        shutil.copy(MIRROR / "js" / name, OUT / "js" / name)
    (OUT / "js" / "master-v3.js").write_text(
        patch_master((OUT / "js" / "master-v3.js").read_text(encoding="utf-8", errors="replace")),
        encoding="utf-8",
    )
    shutil.copy(ROOT / "src" / "js" / "mortgage-calculator.js", OUT / "js" / "mortgage-calculator.js")
    shutil.copy(ROOT / "src" / "config.js", OUT / "assets" / "config.js")
    (OUT / "assets" / "forms.js").write_text(keep_forms, encoding="utf-8")
    (OUT / "css" / "mirror.css").write_text((ROOT / "src" / "mirror.css").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "favicon.png").write_bytes((SRC_IMG / "favicon.png").read_bytes())
    (OUT / ".nojekyll").write_text("", encoding="utf-8")


def write_404() -> None:
    (OUT / "404.html").write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page not found | Rovira Property Management</title>
  <link rel="stylesheet" href="css/styles.css">
  <link rel="stylesheet" href="css/mirror.css">
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA4}');
  </script>
</head>
<body>
  <main class="container" style="padding:80px 20px;text-align:center">
    <h1>Page not found</h1>
    <p><a href="index.html">Back to Rovira Property Management</a></p>
    <p><a href="tel:+1-407-483-4444">{PHONE}</a></p>
  </main>
  <script src="assets/config.js"></script>
  <script src="assets/forms.js"></script>
</body>
</html>
""",
        encoding="utf-8",
    )


def main() -> None:
    paths = sitemap_paths()
    print("paths", len(paths), flush=True)
    rendered = render_all(paths)
    copy_assets()
    cleaned = {}
    for path, html in rendered.items():
        cleaned[path] = clean(html, path)
    if "/our-team" in cleaned and "/about" in cleaned:
        cleaned["/our-team"] = replace_team(cleaned["/our-team"], cleaned["/about"])
    for path, html in cleaned.items():
        write_page(path, html)
    rows = []
    for path in paths:
        if path in NOINDEX or "/page/" in path or path.endswith("/author/rovira-properties-group"):
            continue
        loc = ORIGIN + ("/" if path == "/" else path.rstrip("/") + "/")
        rows.append(f"<url><loc>{html_lib.escape(loc)}</loc></url>")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rows)
        + "\n</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(
        "User-agent: *\nDisallow: /services-step-2\nDisallow: /success\nDisallow: /amp-success\n"
        f"Sitemap: {ORIGIN}/sitemap.xml\n",
        encoding="utf-8",
    )
    (OUT / "index").mkdir(parents=True, exist_ok=True)
    (OUT / "index" / "index.html").write_text(
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><link rel="canonical" href="{ORIGIN}/">'
        f'<meta http-equiv="refresh" content="0; url=../"><title>Rovira Property Management</title>'
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
        f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
        f"gtag('js', new Date());gtag('config', '{GA4}');</script>"
        f'</head><body><p><a href="../">Rovira Property Management</a></p>'
        f'<script src="../assets/config.js"></script><script src="../assets/forms.js"></script></body></html>',
        encoding="utf-8",
    )
    write_404()
    print("wrote", len(cleaned), "pages")


if __name__ == "__main__":
    main()
