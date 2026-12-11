#!/usr/bin/env python3
"""Builds the lawnoo.com static site into public/.

Each page lives in src/<lang>/<name>.html. Its first line is a JSON comment with the page's
title, description and header colour. The text above `<!-- body -->` goes in the coloured
header, the rest in <main>. This script wraps every page with the shared header and footer.

  python3 build.py          build public/
  python3 build.py serve    build, then serve public/ on http://localhost:8000 with clean URLs
"""
import html
import http.server
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = "https://lawnoo.com"

# Store links. Empty shows a "coming soon" badge instead of a link.
APP_STORE_URL = ""
GOOGLE_PLAY_URL = ""

PAGES = ["index", "plus", "privacy", "terms", "delete-account", "support"]

T = {
    "en": {
        "dir": "ltr", "prefix": "", "other": "ar", "other_name": "العربية",
        "skip": "Skip to content", "menu": "Menu",
        "nav": [("plus", "Plus"), ("index#grown-ups", "For grown-ups"), ("support", "Help")],
        "foot": [("privacy", "Privacy"), ("terms", "Terms"), ("delete-account", "Delete your account"), ("support", "Help and contact")],
        "tagline": "Made with care for kids and the grown-ups who love them.",
        "rights": "© 2026 Lawnoo. All rights reserved.",
        "logo": '<span><span>Law</span><span class="n">n</span><span class="o1">o</span><span class="o2">o</span></span>',
        "home": "Lawnoo home",
        "app_store": ("Download on the", "App Store"), "play": ("Get it on", "Google Play"),
        "soon": "Coming soon to",
    },
    "ar": {
        "dir": "rtl", "prefix": "/ar", "other": "en", "other_name": "English",
        "skip": "انتقل إلى المحتوى", "menu": "القائمة",
        "nav": [("plus", "بلس"), ("index#grown-ups", "للكبار"), ("support", "المساعدة")],
        "foot": [("privacy", "الخصوصية"), ("terms", "الشروط"), ("delete-account", "حذف حسابك"), ("support", "المساعدة والتواصل")],
        "tagline": "صُنع بعناية للأطفال وللكبار الذين يحبونهم.",
        "rights": "© 2026 لونو. جميع الحقوق محفوظة.",
        "logo": "لونو",
        "home": "لونو، الصفحة الرئيسية",
        "app_store": ("حمّله من", "App Store"), "play": ("احصل عليه من", "Google Play"),
        "soon": "قريبًا على",
    },
}

APPLE = '<svg width="28" height="28" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M16.4 12.6c0-2.4 2-3.5 2-3.6-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.1-2.8.9-3.5.9s-1.9-.9-3.1-.8C6.8 7.3 5.3 8.2 4.5 9.6c-1.7 2.9-.4 7.2 1.2 9.6.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8s1.9.8 3.1.8c1.3 0 2.1-1.2 2.9-2.4.9-1.3 1.3-2.6 1.3-2.7 0 0-2.7-1-2.7-3.9zM14.1 5.5c.6-.8 1.1-1.9 1-3-.9 0-2.1.6-2.7 1.4-.6.7-1.1 1.8-1 2.9 1 .1 2.1-.5 2.7-1.3z"/></svg>'
PLAY = '<svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 3l10 9-10 9z" fill="#2EC4A6"/><path d="M4 3l13 7.4-3 1.6z" fill="#3D7BFF"/><path d="M4 21l13-7.4-3-1.6z" fill="#FF5D73"/><path d="M17 10.4l3 1.6-3 1.6-3-1.6z" fill="#FFC542"/></svg>'
BURGER = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1E2340" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def url(lang, page):
    """Clean URL of a page, with an optional #anchor."""
    name, _, anchor = page.partition("#")
    path = T[lang]["prefix"] + ("/" if name == "index" else "/" + name)
    return path + ("#" + anchor if anchor else "")


def stores(lang):
    t = T[lang]
    out = []
    for link, icon, (small, big) in ((APP_STORE_URL, APPLE, t["app_store"]), (GOOGLE_PLAY_URL, PLAY, t["play"])):
        if link:
            out.append(f'<a class="store" href="{link}">{icon}<span><small>{small}</small><b>{big}</b></span></a>')
        else:
            out.append(f'<span class="store soon">{icon}<span><small>{t["soon"]}</small><b>{big}</b></span></span>')
    return '<div class="stores">' + "".join(out) + "</div>"


def page(lang, name, meta, head, body):
    t = T[lang]
    here = url(lang, name)
    other = url(t["other"], name)
    nav = "".join(
        f'<a href="{url(lang, p)}"{" aria-current=page" if p == name else ""}>{label}</a>' for p, label in t["nav"]
    )
    menu = "".join(f'<a href="{url(lang, p)}">{label}</a>' for p, label in t["nav"] + t["foot"])
    foot = "".join(f'<a href="{url(lang, p)}">{label}</a>' for p, label in t["foot"])
    font_lang = ' lang="ar"' if t["other"] == "ar" else ' lang="en"'
    head = head.replace("{{stores}}", stores(lang))
    body = body.replace("{{stores}}", stores(lang))
    title = html.escape(meta["title"])
    desc = html.escape(meta["description"])
    return f"""<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{here}">
<link rel="alternate" hreflang="{lang}" href="{SITE}{here}">
<link rel="alternate" hreflang="{t['other']}" href="{SITE}{other}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#FFD76A">
<link rel="icon" href="/assets/img/chick.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/BalooBhaijaan2.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="top {meta.get('theme', '')}">
<div class="wrap">
<div class="bar">
<a class="logo" href="{url(lang, 'index')}" aria-label="{t['home']}"><img src="/assets/img/chick.svg" alt="" width="46" height="46">{t['logo']}</a>
<nav class="nav" aria-label="{t['menu']}">
<div class="nav-links">{nav}</div>
<a class="lang" href="{other}" lang="{t['other']}" hreflang="{t['other']}">{t['other_name']}</a>
<details class="menu"><summary aria-label="{t['menu']}">{BURGER}</summary><div class="menu-list">{menu}</div></details>
</nav>
</div>
{head.strip()}
</div>
</header>
<main id="main">
{body.strip()}
</main>
<footer class="foot">
<div class="wrap">
<div><a class="logo" href="{url(lang, 'index')}">{t['logo']}</a><p>{t['tagline']}</p><p class="rights">{t['rights']}</p></div>
<nav aria-label="Footer">{foot}<a href="{other}" lang="{t['other']}">{t['other_name']}</a></nav>
</div>
</footer>
<script src="/assets/forms.js" defer></script>
</body>
</html>
"""


def read(path):
    text = path.read_text(encoding="utf-8")
    first, rest = text.split("\n", 1)
    meta = json.loads(re.fullmatch(r"<!--(.*)-->", first.strip()).group(1))
    head, body = rest.split("<!-- body -->", 1)
    return meta, head, body


def build():
    count = 0
    for lang in T:
        for name in PAGES:
            meta, head, body = read(SRC / lang / f"{name}.html")
            out = OUT / T[lang]["prefix"].lstrip("/") / f"{name}.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(lang, name, meta, head, body), encoding="utf-8")
            count += 1
    meta, head, body = read(SRC / "404.html")
    (OUT / "404.html").write_text(page("en", "index", meta, head, body), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}{url(lang, n)}</loc></url>" for lang in T for n in PAGES)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
    )
    print(f"Built {count} pages and 404 into {OUT}")


class CleanUrls(http.server.SimpleHTTPRequestHandler):
    """Serves /privacy from privacy.html, like Cloudflare Pages does."""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(OUT), **k)

    def send_head(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        file = OUT / path.lstrip("/")
        if not file.exists() and (OUT / (path.lstrip("/") + ".html")).exists():
            self.path = path + ".html"
        elif path.rstrip("/") == "/ar":
            self.path = "/ar/index.html"
        elif not file.exists():
            self.path = "/404.html"
        return super().send_head()


if __name__ == "__main__":
    build()
    if sys.argv[1:] == ["serve"]:
        print("Serving on http://localhost:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), CleanUrls).serve_forever()
