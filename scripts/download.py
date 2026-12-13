"""Download the CICIoT2023 CSV files from the official source.

The files come from the Canadian Institute for Cybersecurity (University of
New Brunswick). This kit does not include or redistribute the data.

Dataset page: https://www.unb.ca/cic/datasets/iotdataset-2023.html

Examples:
    python scripts/download.py                 # every CSV file
    python scripts/download.py --max-files 5   # a quick start with 5 files
    python scripts/download.py --list          # show what would be downloaded

CIC asks for a short free form (name and email) before it shows the files.
Fill it in on the dataset page first. If the script then still finds no
files, copy the address of the folder that lists the CSV files from your
browser and pass it with --url, or download the CSV files in your browser
and put them in data/raw/.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

DEFAULT_URL = "http://cicresearch.ca/IOTDataset/CIC_IOT_Dataset2023/"
UA = {"User-Agent": "baseline-lab-kit/1.0"}


class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)


def list_links(url: str) -> list[str]:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode("utf-8", "replace")
    p = _Links()
    p.feed(html)
    return [urllib.parse.urljoin(url, h) for h in p.links]


def crawl(start: str, max_depth: int = 4) -> list[str]:
    """Find CSV links under start, following sub-folders of the same listing only."""
    start = start if start.endswith("/") else start + "/"
    seen, found, queue = set(), [], [(start, 0)]
    while queue:
        url, depth = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            links = list_links(url)
        except Exception as e:  # noqa: BLE001
            print(f"  could not read {url}: {e}")
            continue
        for link in links:
            if not link.startswith(start) or link == url:
                continue
            path = urllib.parse.urlparse(link).path
            if path.lower().endswith(".csv"):
                found.append(link)
            elif path.endswith("/") and depth < max_depth and "?" not in link:
                queue.append((link, depth + 1))
    return sorted(set(found))


def download(url: str, dest: str, retries: int = 3) -> None:
    tmp = dest + ".part"
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                while True:
                    block = r.read(1 << 20)
                    if not block:
                        break
                    f.write(block)
            os.replace(tmp, dest)
            return
        except Exception as e:  # noqa: BLE001
            print(f"    attempt {attempt} failed: {e}")
            time.sleep(3 * attempt)
    raise RuntimeError(f"Could not download {url}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default=DEFAULT_URL)
    p.add_argument("--out", default="data/raw")
    p.add_argument("--max-files", type=int, default=None)
    p.add_argument("--match", default=None, help="only files whose path contains this text, e.g. MERGED")
    p.add_argument("--list", action="store_true", help="only list the files")
    a = p.parse_args(argv)

    print(f"Looking for CSV files under {a.url}")
    files = crawl(a.url)
    if a.match:
        files = [f for f in files if a.match.lower() in f.lower()]
    else:
        merged = [f for f in files if "merged" in f.lower()]
        if merged and len(merged) < len(files):
            print("Both merged and per-part CSV files were found. They hold the same rows, so only\n"
                  "the merged files are used. Pass --match with another folder name to change this.")
            files = merged
    if not files:
        sys.exit(
            "No CSV files found at that address.\n"
            "CIC shows a short free form (name and email) before the files.\n"
            "1. Open https://www.unb.ca/cic/datasets/iotdataset-2023.html and click the download link.\n"
            "2. Fill in the form. You will reach a page that lists the dataset folders.\n"
            "3. Copy that page's address and run: python scripts/download.py --url <address>\n"
            "   Or download the CSV files in your browser and put them in data/raw/."
        )
    if a.max_files:
        files = files[: a.max_files]
    print(f"Found {len(files)} file(s)")
    if a.list:
        print("\n".join(files))
        return
    os.makedirs(a.out, exist_ok=True)
    for i, url in enumerate(files, 1):
        name = re.sub(r"[^A-Za-z0-9._-]", "_", urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(url).path)))
        dest = os.path.join(a.out, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            print(f"  [{i}/{len(files)}] {name} already here, skipping")
            continue
        print(f"  [{i}/{len(files)}] {name}")
        download(url, dest)
    print(f"Done. Files are in {a.out}/")


if __name__ == "__main__":
    main()
