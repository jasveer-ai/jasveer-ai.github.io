#!/usr/bin/env python3
"""Link integrity checks for this intentionally single-page user site.

Parses index.html and asserts:
  * every relative HTML href targets an existing local file
  * every fragment href targets an existing element id in index.html
"""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "index.html"


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])


def is_external(href):
    parts = urlsplit(href)
    return bool(parts.scheme) or href.startswith("//")


def main():
    parser = LinkParser()
    parser.feed(PAGE.read_text(encoding="utf-8"))
    parser.close()

    failures = []
    for href in parser.hrefs:
        if is_external(href):
            continue

        parts = urlsplit(href)
        path, fragment = parts.path, parts.fragment

        if path:
            target = (ROOT / path).resolve()
            if not target.is_file():
                failures.append(f"missing local file: href={href!r} -> {target}")

        if fragment and fragment not in parser.ids:
            failures.append(f"missing fragment id: href={href!r} -> #{fragment}")

    if failures:
        print("RED")
        for failure in failures:
            print(f"  FAIL {failure}")
        return 1

    print(f"GREEN: {len(parser.hrefs)} links checked, all local targets exist")
    return 0


if __name__ == "__main__":
    sys.exit(main())
