"""Collect page urls from a public sitemap.xml into a csv file.

Handles a normal sitemap and a sitemap index (a sitemap that
points to other sitemaps). Only the standard library is used.
"""

import argparse
import csv
import gzip
import sys
import urllib.request
import xml.etree.ElementTree as ET

HEADERS = {"User-Agent": "Mozilla/5.0 (sitemap-url-collector)"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    # many big sites publish .xml.gz sitemaps
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data


def local(tag):
    # tags come back like {http://www.sitemaps.org/schemas/sitemap/0.9}url
    return tag.rsplit("}", 1)[-1]


def child_text(elem, name):
    for child in elem:
        if local(child.tag) == name and child.text:
            return child.text.strip()
    return ""


def collect(url, seen_sitemaps, rows, max_sitemaps):
    if url in seen_sitemaps or len(seen_sitemaps) >= max_sitemaps:
        return
    seen_sitemaps.add(url)
    print("reading", url)

    try:
        root = ET.fromstring(fetch(url))
    except Exception as e:
        # one broken child sitemap should not kill the whole run
        print("skip", url, "-", e, file=sys.stderr)
        return
    kind = local(root.tag)

    if kind == "sitemapindex":
        for entry in root:
            if local(entry.tag) == "sitemap":
                child_url = child_text(entry, "loc")
                if child_url:
                    collect(child_url, seen_sitemaps, rows, max_sitemaps)
    elif kind == "urlset":
        for entry in root:
            if local(entry.tag) != "url":
                continue
            page = child_text(entry, "loc")
            if page:
                rows.append({
                    "url": page,
                    "lastmod": child_text(entry, "lastmod"),
                    "source_sitemap": url,
                })
    else:
        print("skip, not a sitemap:", url, file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="sitemap urls to csv")
    parser.add_argument("sitemap", help="sitemap url, e.g. https://example.com/sitemap.xml")
    parser.add_argument("-o", "--out", default="urls.csv")
    parser.add_argument("--limit", type=int, default=0, help="stop after this many urls")
    parser.add_argument("--max-sitemaps", type=int, default=50)
    args = parser.parse_args()

    rows = []
    collect(args.sitemap, set(), rows, args.max_sitemaps)

    # drop duplicates, keep first one
    seen = set()
    clean = []
    for row in rows:
        if row["url"] not in seen:
            seen.add(row["url"])
            clean.append(row)

    if args.limit:
        clean = clean[:args.limit]

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["url", "lastmod", "source_sitemap"])
        writer.writeheader()
        writer.writerows(clean)

    print(f"saved {len(clean)} urls to {args.out}")


if __name__ == "__main__":
    main()
