#!/usr/bin/env python3
"""Builds the michaelc.co site from src/ into dist/.

    python3 build.py           build the site
    python3 build.py --serve   build it, then preview at http://localhost:8000

Nothing to install: it only uses what comes with Python.
"""
import hashlib
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "dist"
SITE_NAME = "Michael Chilcott"
SITE_URL = "https://www.michaelc.co"


def read(path):
    """Reads a content file: 'key: value' lines, a '---' line, then the HTML body."""
    meta_text, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = {}
    for line in meta_text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    meta["body"] = fill(body.strip())
    return meta


# Your CV: put a PDF at src/files/cv.pdf and the site hosts it; until then, links go to Google Drive.
CV_FALLBACK = "https://drive.google.com/file/d/1TVYgNgF5wgTOGmmLrJjGeUbqLm2Uz2YG/view?usp=share_link"
CV_URL = "/files/cv.pdf" if (SRC / "files" / "cv.pdf").exists() else CV_FALLBACK
SNIPPETS = {
    "{{availability}}": (SRC / "partials" / "availability.html").read_text(encoding="utf-8").strip(),
    "{{cv}}": CV_URL,
}


def fill(text):
    for key, value in SNIPPETS.items():
        text = text.replace(key, value)
    return text


pages = [read(p) for p in sorted((SRC / "pages").glob("*.html"))]
nav_pages = sorted((p for p in pages if "nav" in p), key=lambda p: int(p["nav"]))
projects = []
for p in sorted((SRC / "projects").glob("*.html")):
    project = read(p)
    project["url"] = f"/work/{project['slug']}/"
    projects.append(project)


def version(path):
    """A short fingerprint of a file, so browsers fetch it again whenever it changes."""
    return hashlib.md5((SRC / path).read_bytes()).hexdigest()[:8]


CSS_V = version("css/style.css")
JS_V = version("js/site.js")


def esc(text):
    return html.escape(text, quote=True)


def layout(page, content, current):
    title = SITE_NAME if page["url"] == "/" else f"{page['title']} — {SITE_NAME}"
    description = page.get("description") or re.sub(r"<[^>]+>|\s+", " ", page["body"]).strip()[:155]
    image = page.get("image") or page.get("thumb") or "headshot.webp"
    current_attr = ' aria-current="page"'
    nav = "\n".join(
        f'        <li><a href="{p["url"]}"{current_attr if p["url"] == current else ""}>{esc(p["title"])}</a></li>'
        for p in nav_pages
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{SITE_URL}{page['url']}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE_URL}/images/{image}">
  <meta property="og:url" content="{SITE_URL}{page['url']}">
  <meta property="og:type" content="website">
  <link rel="preload" href="/fonts/jost-latin.woff2" as="font" type="font/woff2" crossorigin>
  <script>document.documentElement.classList.add('js')</script>
  <link rel="stylesheet" href="/css/style.css?v={CSS_V}">
  <script src="/js/site.js?v={JS_V}" defer></script>
</head>
<body>
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="site-header">
    <div class="header-inner">
      <a class="site-title" href="/">{SITE_NAME}</a>
      <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="site-nav"><span></span></button>
      <nav class="site-nav" id="site-nav" aria-label="Main">
        <ul>
{nav}
        </ul>
      </nav>
    </div>
  </header>
  <main id="content">
{content}
  </main>
</body>
</html>
"""


def write(url, text):
    target = OUT / url.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def img(name, alt, cls="", eager=False):
    loading = "" if eager else ' loading="lazy"'
    cls = f' class="{cls}"' if cls else ""
    return f'<img{cls} src="/images/{name}" alt="{esc(alt)}"{loading} decoding="async">'


def summary(p):
    """The quick facts above each project: role, client, dates and format."""
    rows = [(label, p[key]) for key, label in
            (("role", "Role"), ("client", "Client"), ("when", "When"), ("format", "Format")) if p.get(key)]
    if not rows:
        return ""
    items = "".join(f"<div><dt>{label}</dt><dd>{esc(value)}</dd></div>" for label, value in rows)
    return f'<dl class="project-facts">{items}</dl>\n'


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for folder in ("css", "js", "fonts", "images", "files"):
        if (SRC / folder).exists():
            shutil.copytree(SRC / folder, OUT / folder)

    for page in pages:
        kind = page.get("layout", "text")
        if kind == "home":
            content = f"""    <div class="home">
      <div class="prose">
{page['body']}
      </div>
      <figure>
        <button class="zoom" type="button" data-lightbox aria-label="View full size">{img(page['image'], page['image_alt'], eager=True)}</button>
        <figcaption class="prose">{page['image_credit']}</figcaption>
      </figure>
    </div>"""
        elif kind == "portfolio":
            tiles = "\n".join(
                f'      <li style="--i:{n}"><a href="{p["url"]}">'
                f'<span class="tile-img">{img(p["thumb"], "")}</span>'
                f'<span class="tile-title">{esc(p["title"])}</span></a></li>'
                for n, p in enumerate(projects)
            )
            content = f"""    <h1 class="visually-hidden">{esc(page['title'])}</h1>
    <div class="portfolio-intro prose">
{page['body']}
    </div>
    <ul class="portfolio-grid">
{tiles}
    </ul>"""
        else:
            content = f"""    <div class="page-text prose">
{page['body']}
    </div>"""
        write(page["url"], layout(page, content, page["url"]))

    left = '<svg viewBox="0 0 9 16" aria-hidden="true"><polyline points="7.3,14.7 2.5,8 7.3,1.2"/></svg>'
    right = '<svg viewBox="0 0 9 16" aria-hidden="true"><polyline points="1.7,1.2 6.5,8 1.7,14.7"/></svg>'
    for i, p in enumerate(projects):
        links = []
        if i > 0:
            prev = projects[i - 1]
            links.append(f'<a class="prev" href="{prev["url"]}" aria-label="Previous project: {esc(prev["title"])}">{left}{esc(prev["title"])}</a>')
        if i < len(projects) - 1:
            nxt = projects[i + 1]
            links.append(f'<a class="next" href="{nxt["url"]}" aria-label="Next project: {esc(nxt["title"])}">{esc(nxt["title"])}{right}</a>')
        content = f"""    <div class="project-bar"><a class="close-project" href="/work/" aria-label="Close project and go back to my work"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 3l14 14M17 3L3 17"/></svg></a></div>
    <article class="project">
      <h1 class="visually-hidden">{esc(p['title'])}</h1>
      <div class="project-img">{img(p['image'], p.get('image_alt', ''), eager=True)}</div>
      <div class="prose">
{summary(p)}{p['body']}
      </div>
    </article>
    <nav class="pagination" aria-label="Projects">
      {"".join(links)}
    </nav>"""
        write(p["url"], layout(p, content, "/work/"))

    # Old Squarespace addresses keep working. GitHub Pages can't send real redirects,
    # so each old address gets a tiny page that forwards straight to the new one.
    redirects = {"/583544494043": "/cv/", "/contact-1": "/how-i-work/"}
    redirects.update({p["old_url"]: p["url"] for p in projects if p.get("old_url")})
    for old, new in redirects.items():
        write(old, f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Moved</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{SITE_URL}{new}">
  <meta http-equiv="refresh" content="0; url={new}">
  <script>location.replace("{new}" + location.hash)</script>
</head>
<body><p>This page has moved to <a href="{new}">{SITE_URL}{new}</a>.</p></body>
</html>
""")

    # Tells GitHub Pages which domain the site lives on.
    (OUT / "CNAME").write_text(SITE_URL.split("//")[1] + "\n")

    not_found = {"url": "/404.html", "title": "Page not found", "body": ""}
    (OUT / "404.html").write_text(layout(not_found, """    <div class="page-text prose">
<h1>Page not found</h1>
<p>Sorry, that page doesn’t exist. Try the <a href="/">home page</a> or <a href="/work/">my work</a>.</p>
    </div>""", ""), encoding="utf-8")

    urls = [p["url"] for p in pages] + [p["url"] for p in projects]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {len(pages)} pages and {len(projects)} projects into {OUT.name}/")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Preview at http://localhost:8000  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
