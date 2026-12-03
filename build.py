#!/usr/bin/env python3
"""Fetch each story's published headline, featured image and first paragraph from
news.usni.org and save them to data.json, which index.html displays.

    pip install beautifulsoup4
    python build.py

Tries the WordPress REST API first, then the public story page. A story that can't
be fetched keeps whatever data.json already had for it.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from bs4 import BeautifulSoup

SITE = os.environ.get("USNI_SITE", "https://news.usni.org").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (compatible; usni-top-stories-2026 builder)"
SKIP = "figure, blockquote, aside, script, style, iframe, table, .wp-caption, .wp-block-embed"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def clean(text):
    return " ".join(text.split())


def first_paragraph(html):
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup.select(SKIP):
        tag.decompose()
    for p in soup.find_all("p"):
        text = clean(p.get_text())
        if len(text) > 40:
            return text
    return ""


def from_api(date, slug):
    q = urllib.parse.urlencode({"slug": slug, "_embed": "wp:featuredmedia"})
    posts = json.loads(get(f"{SITE}/wp-json/wp/v2/posts?{q}"))
    if not posts:
        return None
    post = next((p for p in posts if str(p.get("date", "")).startswith(date)), posts[0])
    media = ((post.get("_embedded") or {}).get("wp:featuredmedia") or [{}])[0] or {}
    sizes = (media.get("media_details") or {}).get("sizes") or {}
    image = next((sizes[s]["source_url"] for s in ("large", "medium_large", "medium") if s in sizes), media.get("source_url", ""))
    return {
        "url": post.get("link", ""),
        "title": clean(BeautifulSoup(post["title"]["rendered"], "html.parser").get_text()),
        "image": image or "",
        "alt": clean(media.get("alt_text", "") or ""),
        "paragraph": first_paragraph(post["content"]["rendered"]),
    }


def from_page(date, slug):
    url = f"{SITE}/{date.replace('-', '/')}/{slug}/"
    soup = BeautifulSoup(get(url), "html.parser")

    def meta(prop):
        tag = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
        return (tag.get("content") or "").strip() if tag else ""

    h1 = soup.select_one("h1.entry-title, article h1, h1")
    title = clean(h1.get_text()) if h1 else meta("og:title")
    body = soup.select_one(".entry-content, .single-content, .post-content, article")
    return {
        "url": meta("og:url") or url,
        "title": title,
        "image": meta("og:image"),
        "alt": meta("og:image:alt"),
        "paragraph": first_paragraph(str(body)) if body else "",
    }


def main():
    stories = json.load(open(os.path.join(HERE, "stories.json")))
    out_path = os.path.join(HERE, "data.json")
    old = {}
    if os.path.exists(out_path):
        old = {d["slug"]: d for d in json.load(open(out_path))}

    out, failed = [], []
    for s in stories:
        date, slug = s["date"], s["slug"]
        rec = None
        for fn in (from_api, from_page):
            try:
                rec = fn(date, slug)
                if rec and rec["title"]:
                    rec["source"] = fn.__name__
                    break
            except (urllib.error.URLError, ValueError, KeyError, TypeError) as e:
                print(f"  {fn.__name__} failed for {slug}: {e}", file=sys.stderr)
            rec = None
        if rec is None:
            failed.append(slug)
            rec = old.get(slug, {"url": f"{SITE}/{date.replace('-', '/')}/{slug}/", "title": "", "image": "", "alt": "", "paragraph": ""})
        out.append({"date": date, "slug": slug, **{k: rec.get(k, "") for k in ("url", "title", "image", "alt", "paragraph")}})
        print(f"{'ok ' if slug not in failed else 'MISS'} {date} {slug}")
        time.sleep(float(os.environ.get("USNI_DELAY","0.5")))

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"\nWrote {len(out)} stories to data.json; {len(failed)} could not be fetched.")
    if failed and len(failed) == len(stories):
        sys.exit("news.usni.org could not be reached from here. Run build.py on a computer that can open the site.")


if __name__ == "__main__":
    main()
