"""Step 1: print new NSE filings for your holdings. Standard library only.
Run:  python news_bot.py
"""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# NSE symbol -> start of the company name as it appears in the feed
HOLDINGS = {}

BASE = "https://nsearchives.nseindia.com/content/RSS/"
FEEDS = {
    "Announcement": BASE + "Online_announcements.xml",
    "Board meeting": BASE + "Board_Meetings.xml",
    "Results": BASE + "Financial_Results.xml",
    "Insider trading": BASE + "InsiderTrading.xml",
    "Corporate action": BASE + "Corporate_action.xml",
}
SEEN_FILE = Path(__file__).with_name("seen.json")


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/rss+xml, application/xml, */*",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse(xml_text):
    # Company names such as "M&M" can arrive unescaped and break the parser
    xml_text = re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#)", "&amp;", xml_text.lstrip())
    for item in ET.fromstring(xml_text.encode("utf-8")).iter("item"):
        yield {tag: (item.findtext(tag) or "").strip()
               for tag in ("title", "link", "description", "pubDate")}


def match(title):
    name = title.lower()
    for symbol, prefix in HOLDINGS.items():
        if re.match(re.escape(prefix) + r"\b", name):
            return symbol
    return None


def main():
    seen = set(json.loads(SEEN_FILE.read_text())) if SEEN_FILE.exists() else set()
    found = 0
    for kind, url in FEEDS.items():
        try:
            items = list(parse(fetch(url)))
        except Exception as error:
            print(f"Could not read {kind} feed: {error}")
            continue
        print(f"Checked {kind}: {len(items)} items")
        for item in items:
            symbol = match(item["title"])
            key = "|".join((kind, item["link"], item["pubDate"], item["description"]))
            if symbol and key not in seen:
                seen.add(key)
                found += 1
                print(f"\n[{symbol}] {kind} | {item['pubDate']}")
                print(item["description"])
                print(item["link"])
    SEEN_FILE.write_text(json.dumps(sorted(seen)))
    print(f"\n{found} new item(s) for your holdings.")


if __name__ == "__main__":
    main()
