#!/usr/bin/env python3
"""Build the Interpres website in English and Bangla.

    python3 build.py

Reads config.json and src/i18n.json, wraps every page in src/pages/en/ and
src/pages/bn/ with src/layout.html, and writes the finished site to site/.
English pages go to the site root, Bangla pages to site/bn/.
No packages needed: plain Python 3.8+.
"""
import html
import json
import re
import shutil
from urllib.parse import urlparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
OUT = HERE / "docs"  # GitHub Pages serves this folder

NAV = [("about", "about.html"), ("research", "research.html"), ("projects", "projects.html"),
       ("news", "news.html"), ("events", "events.html"), ("people", "people.html")]
ICONS = {"LinkedIn": "fa-brands fa-linkedin-in", "Facebook": "fa-brands fa-facebook-f",
         "X": "fa-brands fa-x-twitter", "YouTube": "fa-brands fa-youtube", "GitHub": "fa-brands fa-github"}


def front_matter(text):
    m = re.match(r"\s*<!--(.*?)-->\s*", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def cond(text, flags):
    """Keep <!--IF KEY-->...<!--ELSE-->...<!--END--> parts whose KEY is set in config."""
    pat = re.compile(r"<!--IF ([A-Z_]+)-->(.*?)(?:<!--ELSE-->(.*?))?<!--END-->", re.S)
    return pat.sub(lambda m: m.group(2) if flags.get(m.group(1)) else (m.group(3) or ""), text)


def fill(text, values):
    def sub(m):
        if m.group(1) not in values:
            raise KeyError(f"Unknown placeholder {{{{{m.group(1)}}}}}")
        return values[m.group(1)]
    return re.sub(r"\{\{([A-Z_]+)\}\}", sub, text)


def social_html(config, t):
    items = []
    for name, url in config["SOCIAL"].items():
        icon = f'<i class="{ICONS[name]}" aria-hidden="true"></i>'
        if url:
            items.append(f'<li><a href="{html.escape(url)}" aria-label="{config["ORG"]} on {name}">{icon}</a></li>')
    return '<ul class="social">' + "".join(items) + "</ul>" if items else ""


def credits_html(root):
    credits = json.loads((HERE / "photo-credits.json").read_text(encoding="utf-8"))
    rows = []
    for c in sorted(credits, key=lambda c: c["file"]):
        title = html.escape(c["title"].removeprefix("File:").rsplit(".", 1)[0])
        rows.append(
            f'<li><img src="{root}assets/img/photos/{c["file"]}" alt="" loading="lazy">'
            f'<span><a href="{html.escape(c["page"])}">{title}</a><br>'
            f'{html.escape(c["artist"])} · <a href="{html.escape(c["licurl"])}">{html.escape(c["license"])}</a></span></li>')
    return '<ul class="credits">' + "\n".join(rows) + "</ul>"


def main():
    config = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    i18n = json.loads((SRC / "i18n.json").read_text(encoding="utf-8"))
    layout = (SRC / "layout.html").read_text(encoding="utf-8")
    jsonld = (SRC / "jsonld.html").read_text(encoding="utf-8")
    base = {k: v for k, v in config.items() if isinstance(v, str)}
    flags = {"SOCIAL": any(config["SOCIAL"].values()), "EMAIL": bool(config["EMAIL"]), "NEWSLETTER": bool(config["EMAIL"] or config["NEWSLETTER_ACTION"])}
    layout, jsonld = cond(layout, flags), cond(jsonld, flags)
    site_root = urlparse(config["DOMAIN"]).path.rstrip("/") + "/"

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    for name in ("favicon.svg", "robots.txt", "site.webmanifest"):
        (OUT / name).write_text(fill((SRC / name).read_text(encoding="utf-8"), base), encoding="utf-8")

    urls = []
    for lang in ("en", "bn"):
        other = "bn" if lang == "en" else "en"
        t = {k: fill(v, base) for k, v in i18n[lang].items()}
        for page in sorted((SRC / "pages" / lang).rglob("*.html")):
            rel = page.relative_to(SRC / "pages" / lang).as_posix()
            meta, body = front_matter(page.read_text(encoding="utf-8"))
            body = cond(body, flags)
            out_rel = rel if lang == "en" else f"bn/{rel}"
            # 404 pages are served at any missing address, so they link from the site root
            root = site_root if meta.get("root") == "/" else "../" * out_rel.count("/")
            lroot = root + ("bn/" if lang == "bn" else "")
            pretty = lambda p: p[:-len("index.html")] if p.endswith("index.html") else p
            en_rel, bn_rel = rel, f"bn/{rel}"
            other_exists = (SRC / "pages" / other / rel).exists()
            other_href = root + (rel if other == "en" else f"bn/{rel}") if other_exists else root + ("index.html" if other == "en" else "bn/index.html")

            v = dict(base)
            v.update({f"T_{k}": val for k, val in t.items()})
            v.update({
                "LANG": lang, "ROOT": root, "L": lroot,
                "PATH": pretty(out_rel), "EN_PATH": pretty(en_rel), "BN_PATH": pretty(bn_rel),
                "TITLE": fill(meta.get("title", config["ORG"]), base),
                "DESCRIPTION": fill(meta.get("description", ""), base),
                "OG_IMAGE": f'assets/img/photos/{meta["photo"]}' if meta.get("photo") else "assets/img/og-image.png",
            })
            nav = []
            for key, href in NAV:
                cur = ' aria-current="page"' if meta.get("nav") == key else ""
                nav.append(f'<li><a href="{lroot}{href}"{cur}>{t["NAV_" + key.upper()]}</a></li>')
            v["NAV"] = "\n          ".join(nav)
            cur_name, other_name = i18n[lang]["LANG_NAME"], i18n[other]["LANG_NAME"]
            pair = [(lang, f'<span aria-current="true" lang="{lang}">{cur_name}</span>'),
                    (other, f'<a href="{other_href}" hreflang="{other}" lang="{other}">{other_name}</a>')]
            pair.sort(key=lambda p: p[0] != "en")
            v["LANGS"] = "".join(x for _, x in pair)
            v["OTHER_LANG_LINK"] = f'<a href="{other_href}" hreflang="{other}" lang="{other}">{other_name}</a>'
            v["SOCIAL"] = social_html(config, t)
            v["CREDITS"] = credits_html(root)
            v["SEARCH_META"] = ""
            v["JSONLD"] = ""
            if meta.get("jsonld") == "yes":
                v["JSONLD"] = fill(jsonld, v)
                if lang == "en":
                    v["SEARCH_META"] = ('<meta name="claude:search" content="Bilingual website of an independent research institute on AI, language and international law. '
                                        'Visitors read the case for accountable AI in every language, the evidence, research programmes, the first study, news, events and team pages in English or Bangla. '
                                        'Bold think-tank manifesto look: huge black type on warm paper, one signal red, black and white photographs. Also: NGO website, research institute homepage.">')

            phead = ""
            if meta.get("h1"):
                crumbs = [f'<a href="{lroot}index.html">{t["HOME"]}</a>']
                if meta.get("parent"):
                    crumbs.append(f'<a href="{lroot}{meta["parent"]}.html">{t["NAV_" + meta["parent"].upper()]}</a>')
                crumbs.append(f'<span aria-current="page">{fill(meta.get("crumb", meta["h1"]), base)}</span>')
                img = ""
                if meta.get("photo"):
                    img = (f'<figure class="phead-photo"><img src="{root}assets/img/photos/{meta["photo"]}" '
                           f'alt="{meta.get("photo_alt", "")}"></figure>')
                label = f'<p class="label">{fill(meta["label"], base)}</p>' if meta.get("label") else ""
                lede = f'<p class="lede">{fill(meta["lede"], base)}</p>' if meta.get("lede") else ""
                sep = '<span aria-hidden="true">/</span>'
                phead = (f'    <section class="phead"><div class="wrap">'
                         f'<nav class="crumbs" aria-label="Breadcrumb">{sep.join(crumbs)}</nav>{label}'
                         f'<h1>{fill(meta["h1"], base)}</h1>{lede}{img}</div></section>')
            v["PHEAD"] = phead
            v["BODY"] = fill(body, v)
            html_out = fill(layout, v)

            dest = OUT / out_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html_out, encoding="utf-8")
            if meta.get("sitemap", "yes") != "no":
                urls.append(f'{config["DOMAIN"]}/{pretty(out_rel)}')

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{u}</loc></url>" for u in urls]
    sitemap.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    print(f"Built {len(urls)} pages into {OUT}")


if __name__ == "__main__":
    main()
