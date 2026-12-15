"""把 README.md 里“最近写的”那一段，换成网站 RSS 里最新的几篇文章。只用标准库。"""
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://520wcf.com/rss.xml"
README = "README.md"
COUNT = 6
START, END = "<!-- posts:start -->", "<!-- posts:end -->"


def fetch(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as err:  # 网络抖动就再试
            last = err
            time.sleep(5 * (attempt + 1))
    raise last


def main():
    try:
        root = ET.fromstring(fetch(FEED))
    except Exception as err:
        print(f"没取到文章列表，这次不更新：{err}")
        return 0

    lines = []
    for item in root.findall("./channel/item")[:COUNT]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link.startswith("https://520wcf.com/"):
            continue
        day = ""
        try:
            day = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
        except Exception:
            pass
        title = title.replace("[", "［").replace("]", "］").replace("|", "｜")
        lines.append(f"- [{title}]({link})" + (f" · {day}" if day else ""))
    if not lines:
        print("文章列表是空的，这次不更新")
        return 0

    text = open(README, encoding="utf-8").read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        print("README 里没找到 posts:start / posts:end 标记")
        return 1
    block = START + "\n" + "\n".join(lines) + "\n" + END
    new = pattern.sub(lambda _: block, text)
    if new == text:
        print("没有新文章")
        return 0
    open(README, "w", encoding="utf-8").write(new)
    print(f"已更新 {len(lines)} 篇")
    return 0


if __name__ == "__main__":
    sys.exit(main())
