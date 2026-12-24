#!/usr/bin/env python3
"""Build the site's HTML and sitemap from src/. Run it after editing anything in src/.

    python3 tools/build.py          write the pages
    python3 tools/build.py --check  report pages that differ from src/, write nothing
"""
import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://lnkh.xyz"
LANGS = ("en", "ms")


@dataclass(frozen=True)
class Page:
    route: str
    kind: str  # "page", "legal" or "404"
    nav: str | None = None


PAGES = [
    Page("home", "page"),
    Page("about", "page", "about"),
    Page("projects", "page", "projects"),
    Page("contact", "page", "contact"),
    Page("games/simplesudoku", "page"),
    Page("games/simplesudoku/privacy", "legal"),
    Page("games/simplesudoku/terms", "legal"),
    Page("games/simplesos", "page"),
    Page("games/simplesos/privacy", "legal"),
    Page("games/simplesos/terms", "legal"),
    Page("404", "404"),
]


def url_for(route: str, lang: str) -> str:
    prefix = "" if lang == "en" else f"/{lang}"
    return f"{prefix}/" if route == "home" else f"{prefix}/{route}/"


def output_path(route: str, lang: str) -> str:
    if route == "404":
        return "404.html" if lang == "en" else f"{lang}/404.html"
    return url_for(route, lang).lstrip("/") + "index.html"


def read(root: Path, relative: str) -> str:
    try:
        return (root / relative).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit(f"Missing source file: {relative}")


def content(root: Path, relative: str) -> tuple[dict, str]:
    """Split a content file into its leading `<!-- key: value -->` lines and the rest."""
    text, meta = read(root, relative), {}
    while match := re.match(r"<!-- (title|description): (.*?) -->\n", text):
        meta[match[1]] = match[2]
        text = text[match.end():]
    return meta, text


def other(lang: str) -> str:
    return "ms" if lang == "en" else "en"


def language_link(page: Page, lang: str, root: Path) -> str:
    if page.kind == "legal":  # both languages are on this page
        return '<a href="#ms" lang="ms" data-lang-jump>Bahasa Malaysia</a>'
    target = other(lang)
    name = json.loads(read(root, f"src/strings/{target}.json"))["language_name"]
    route = "home" if page.kind == "404" else page.route
    return f'<a href="{url_for(route, target)}" lang="{target}" hreflang="{target}">{name}</a>'


def html_attrs(s: dict) -> str:
    """Wording that theme.js and nav.js put on the page after it loads."""
    keys = {"theme-word": "theme", "light": "light", "dark": "dark", "to-light": "to_light",
            "to-dark": "to_dark", "menu-open": "open_menu", "menu-close": "close_menu"}
    return "".join(f' data-{attr}="{s[key]}"' for attr, key in keys.items())


def head_meta(page: Page, meta: dict, lang: str) -> str:
    if page.kind == "404":
        return '  <meta name="robots" content="noindex">\n'
    title, description = meta["title"], meta["description"]
    url = SITE + url_for(page.route, lang)
    alternates = ""
    if page.kind == "page":
        alternates = "".join(
            f'  <link rel="alternate" hreflang="{code}" href="{SITE}{url_for(page.route, target)}">\n'
            for code, target in (("en", "en"), ("ms", "ms"), ("x-default", "en")))
    return (
        f'  <meta name="description" content="{description}">\n'
        f'  <link rel="canonical" href="{url}">\n'
        f'{alternates}'
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:site_name" content="lnkh.xyz">\n'
        f'  <meta property="og:title" content="{title}">\n'
        f'  <meta property="og:description" content="{description}">\n'
        f'  <meta property="og:url" content="{url}">\n'
    )


def theme_button(s: dict) -> str:
    return (f'<button class="theme-toggle" type="button" data-theme-toggle '
            f'aria-label="{s["switch_theme"]}">{s["theme"]}</button>')


def header_controls(page: Page, s: dict, lang: str, link: str) -> str:
    if page.kind == "404":
        link = link.replace("<a ", '<a class="lang-link" ', 1)
        return f"      {link}\n      {theme_button(s)}\n"
    items = []
    for name in ("about", "projects", "contact"):
        current = ' aria-current="page"' if page.nav == name else ""
        items.append(f'          <li><a href="{url_for(name, lang)}"{current}>{s[name]}</a></li>\n')
    items.append('          <li><a href="https://lesterngkimho.my">lesterngkimho.my</a></li>\n')
    if link:
        items.append(f'          <li class="nav-lang">{link}</li>\n')
    items.append(f'          <li class="nav-theme">{theme_button(s)}</li>\n')
    return (
        '      <button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" '
        f'aria-controls="site-nav" aria-label="{s["open_menu"]}"><span class="nav-toggle-icon" aria-hidden="true"></span></button>\n'
        f'      <nav id="site-nav" aria-label="{s["menu_label"]}">\n'
        "        <ul>\n" + "".join(items) + "        </ul>\n"
        "      </nav>\n"
        f"      {theme_button(s)}\n"
    )


def tail(page: Page, s: dict) -> str:
    theme = '  <script src="/assets/js/theme.js" defer></script>\n'
    if page.kind == "404":
        return theme
    return (
        "\n"
        '  <footer class="site-footer">\n'
        '    <div class="wrap">\n'
        "      <p>&copy; 2026 lnkh.xyz · Lester Ng Kim Ho</p>\n"
        f'      <p class="credits">{s["credits"]}</p>\n'
        "    </div>\n"
        "  </footer>\n" + theme + '  <script src="/assets/js/nav.js" defer></script>\n'
        + ('  <script src="/assets/js/lang.js" defer></script>\n' if page.kind == "legal" else "")
    )


def render(page: Page, lang: str, root: Path = ROOT) -> str:
    s = json.loads(read(root, f"src/strings/{lang}.json"))
    name = "both" if page.kind == "legal" else lang
    meta, main = content(root, f"src/pages/{page.route}/{name}.html")
    touch = '  <link rel="apple-touch-icon" href="/assets/img/monogram-black-on-white-400.png">\n'
    return Template(read(root, "src/template.html")).substitute(
        lang=lang,
        html_attrs=html_attrs(s),
        title=meta["title"],
        head_meta=head_meta(page, meta, lang),
        touch_icon="" if page.kind == "404" else touch,
        skip=s["skip"],
        home=url_for("home", lang),
        header_controls=header_controls(
            page, s, lang, language_link(page, lang, root)),
        main=main,
        tail=tail(page, s),
    )


def sitemap() -> str:
    urls = "".join(
        f"  <url><loc>{SITE}{url_for(page.route, lang)}</loc></url>\n"
        for lang in LANGS
        for page in PAGES
        if page.kind != "404" and (lang == "en" or page.kind != "legal")
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


def build(root: Path = ROOT) -> dict[str, str]:
    """Return every generated file as {relative path: text}."""
    outputs = {}
    for lang in LANGS:
        for page in PAGES:
            if page.kind == "legal" and lang != "en":
                continue
            outputs[output_path(page.route, lang)] = render(page, lang, root)
    outputs["sitemap.xml"] = sitemap()
    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    stale = []
    for relative, text in build(args.root).items():
        dest = args.root / relative
        if dest.is_file() and dest.read_text(encoding="utf-8") == text:
            continue
        stale.append(relative)
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
    for relative in stale:
        print(f"{'out of date' if args.check else 'wrote'}: {relative}")
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
