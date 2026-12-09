#!/usr/bin/env python3
"""Fill the BLOG-POST-LIST block in README.md with the latest posts from the blog RSS feed.

Shows min(5, number of posts) posts and a heading that says how many are listed.
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FEED = "https://yasinkaratoprak.com/blog/rss/"
MAX_POSTS = 5
README = Path(__file__).resolve().parents[2] / "README.md"
START = "<!-- BLOG-POST-LIST:START -->"
END = "<!-- BLOG-POST-LIST:END -->"
TZ = ZoneInfo("Europe/Istanbul")


def fetch_posts():
    req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    posts = []
    for item in root.iter("item"):
        title = html.unescape((item.findtext("title") or "").strip())
        url = (item.findtext("link") or "").strip()
        pub = item.findtext("pubDate")
        if not title or not url:
            continue
        date = parsedate_to_datetime(pub).astimezone(TZ) if pub else None
        posts.append((title, url, date))
    return posts[:MAX_POSTS]


def render(posts):
    n = len(posts)
    if n == 0:
        heading = "### `04` / latest writing"
        lines = ["_No posts yet._"]
    else:
        heading = "### `04` / last post" if n == 1 else f"### `04` / last {n} posts"
        lines = []
        for title, url, date in posts:
            title = title.replace("[", "\\[").replace("]", "\\]")
            suffix = f" · {date.strftime('%b')} {date.day}, {date.year}" if date else ""
            lines.append(f"- [{title}]({url}){suffix}")
    return "\n".join([START, heading, "", *lines, END])


def main():
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        sys.exit("BLOG-POST-LIST markers not found in README.md")
    new = pattern.sub(lambda _: render(fetch_posts()), text, count=1)
    if new != text:
        README.write_text(new, encoding="utf-8")
        print("README updated")
    else:
        print("No change")


if __name__ == "__main__":
    main()
