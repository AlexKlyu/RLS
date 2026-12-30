import os
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HOST = "rocketlauncher.space"
BASE = "https://" + HOST
# nginx routes on the server (index.html and simulator.html are server-side symlinks)
ROUTES = {"/": "main.html", "/index.html": "main.html", "/simulator": "cr3bp.html",
          "/simulator.html": "cr3bp.html", "/ielts": "ielts/index.html"}
PROXIED = ("/streamlit/", "/lagrange/")
ENDPOINTS = {"/hit", "/_deploy"}
# problems already present when this check was added: reported as warnings, not failures
KNOWN = set(os.environ.get("KNOWN_PROBLEMS", "").split())

errors, warnings = [], []


def problem(key, msg):
    (warnings if key in KNOWN else errors).append((key, msg))


def to_file(path):
    """Site path -> repo file, True for non-file routes, None if nothing is served there."""
    if path in ENDPOINTS or path.startswith(PROXIED):
        return True
    if path in ROUTES:
        return ROUTES[path] if os.path.isfile(ROUTES[path]) else None
    rel = path.lstrip("/")
    if path.endswith("/"):
        rel += "index.html"
    if any(p.startswith(".") for p in rel.split("/")):
        return None
    return rel if os.path.isfile(rel) else None


def site_path(url, page_url):
    u = urlsplit(urljoin(page_url, url))
    if u.scheme not in ("http", "https") or u.hostname not in (HOST, "www." + HOST):
        return None
    return unquote(u.path) or "/"


class Links(HTMLParser):
    ATTRS = {"href", "src", "poster", "data"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in self.ATTRS and v and not v.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
                if "${" in v or "{{" in v:
                    continue
                self.urls.append((tag, v.strip()))


# sitemap
sitemap_pages = set()
try:
    root = ET.parse("sitemap.xml").getroot()
    if root.tag != "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset":
        problem("sitemap:root", "sitemap.xml: root element is not a sitemaps.org <urlset>")
    locs = [e.text.strip() for e in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if e.text]
    alts = [e.get("href", "") for e in root.iter("{http://www.w3.org/1999/xhtml}link")]
    if not locs:
        problem("sitemap:empty", "sitemap.xml has no <loc>")
    for url in locs + alts:
        if not url.startswith(BASE + "/"):
            problem("sitemap:" + url, "sitemap.xml: %s is not on %s" % (url, BASE))
            continue
        path = urlsplit(url).path or "/"
        f = to_file(path)
        if not f:
            problem("sitemap:" + path, "sitemap.xml: %s has no file in the repo" % url)
        elif isinstance(f, str) and f.endswith(".html"):
            sitemap_pages.add(f)
except (ET.ParseError, OSError) as e:
    problem("sitemap:parse", "sitemap.xml is not valid XML: %s" % e)

# pages
pages = []
for d, dirs, files in os.walk("."):
    dirs[:] = sorted(x for x in dirs if not x.startswith("."))
    pages += [os.path.join(d, f)[2:] for f in sorted(files) if f.endswith(".html")]

for page in pages:
    with open(page, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if text.startswith("google-site-verification") or "yandex-verification" in text[:300]:
        continue
    p = Links()
    p.feed(text)
    page_url = BASE + "/" + page
    has_vjs = False
    for tag, url in p.urls:
        path = site_path(url, page_url)
        if path is None:
            continue
        if tag == "script" and path == "/v.js":
            has_vjs = True
        if not to_file(path):
            problem("link:%s:%s" % (page, path), "%s: <%s> %s -> %s is missing" % (page, tag, url, path))
    if page in sitemap_pages and not has_vjs:
        problem("vjs:" + page, "%s is in sitemap.xml but does not include /v.js" % page)

if not os.path.isfile("v.js"):
    problem("vjs:file", "v.js is missing")

for key, msg in warnings:
    print("::warning::%s  [known: %s]" % (msg, key))
for key, msg in errors:
    print("::error::%s  [key: %s]" % (msg, key))
print("checked %d pages, %d sitemap pages: %d errors, %d known warnings"
      % (len(pages), len(sitemap_pages), len(errors), len(warnings)))
sys.exit(1 if errors else 0)
