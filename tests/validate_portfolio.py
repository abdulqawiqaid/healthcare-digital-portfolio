#!/usr/bin/env python3
"""Dependency-free checks for the GitHub Pages portfolio source."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
INDEX = SITE / "index.html"
CSS = SITE / "style.css"


class PortfolioParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.images: list[dict[str, str]] = []
        self.links: list[str] = []
        self.h1_count = 0
        self.descriptions: list[str] = []
        self.canonicals: list[str] = []
        self.json_ld: list[str] = []
        self._script_type = ""
        self._script_data = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {key: value or "" for key, value in attrs}
        if "id" in attrs_dict:
            self.ids.append(attrs_dict["id"])
        if tag == "h1":
            self.h1_count += 1
        if tag == "img":
            self.images.append(attrs_dict)
        if tag == "a" and attrs_dict.get("href"):
            self.links.append(attrs_dict["href"])
        if tag == "meta" and attrs_dict.get("name", "").lower() == "description":
            self.descriptions.append(attrs_dict.get("content", ""))
        if tag == "link" and attrs_dict.get("rel", "").lower() == "canonical":
            self.canonicals.append(attrs_dict.get("href", ""))
        if tag == "script":
            self._script_type = attrs_dict.get("type", "")
            self._script_data = ""

    def handle_data(self, data: str) -> None:
        if self._script_type == "application/ld+json":
            self._script_data += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._script_type == "application/ld+json":
            self.json_ld.append(self._script_data)
            self._script_type = ""
            self._script_data = ""


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    sys.exit(1)


if not INDEX.is_file() or not CSS.is_file():
    fail("docs/index.html or docs/style.css is missing")

html = INDEX.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")
parser = PortfolioParser()
parser.feed(html)

if parser.h1_count != 1:
    fail(f"Expected exactly one H1, found {parser.h1_count}")
if len(set(parser.ids)) != len(parser.ids):
    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    fail(f"Duplicate HTML IDs: {duplicates}")
if not parser.descriptions or not parser.descriptions[0].strip():
    fail("Missing meta description")
if len(parser.canonicals) != 1 or not parser.canonicals[0].startswith("https://"):
    fail("Expected one absolute canonical URL")
if not parser.json_ld:
    fail("Missing JSON-LD structured data")
for block in parser.json_ld:
    try:
        json.loads(block)
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON-LD: {exc}")
for image in parser.images:
    if not image.get("alt", "").strip():
        fail(f"Image is missing alt text: {image.get('src', '(no src)')}")
    src = image.get("src", "")
    if src and not urlparse(src).scheme and not src.startswith("data:"):
        target = (SITE / src.split("#", 1)[0].split("?", 1)[0]).resolve()
        if not target.is_file():
            fail(f"Broken local image reference: {src}")
for href in parser.links:
    parsed = urlparse(href)
    if href.startswith("#"):
        anchor = href[1:]
        if anchor and anchor not in parser.ids:
            fail(f"Broken in-page anchor: {href}")
    elif not parsed.scheme and not href.startswith("//"):
        path = parsed.path
        if path:
            target = (SITE / path).resolve()
            if not target.is_file():
                fail(f"Broken local link: {href}")
if not re.search(r"@media\s*\(max-width:", css):
    fail("Missing responsive CSS breakpoint")
if "focus-visible" not in css:
    fail("Missing visible keyboard focus styles")
if not (SITE / "robots.txt").is_file() or not (SITE / "sitemap.xml").is_file():
    fail("robots.txt or sitemap.xml is missing")
try:
    ET.parse(SITE / "sitemap.xml")
except ET.ParseError as exc:
    fail(f"Invalid sitemap XML: {exc}")


# The approved portrait is stored as a PNG in the Android source assets.
portrait_url = "https://raw.githubusercontent.com/abdulqawiqaid/healthcare-digital-portfolio/main/android-portfolio/app/src/main/assets/www/assets/profile-portrait-final.png"
if portrait_url not in html:
    fail("Portfolio page must use the final PNG portrait source")
if "assets/profile-portrait.webp" in html:
    fail("Legacy WebP portrait reference must not be used")
android_index = ROOT / "android-portfolio/app/src/main/assets/www/index.html"
sync_worker = ROOT / "android-portfolio/app/src/main/java/org/abdulqawiqaid/portfolio/ContentSyncWorker.kt"
if not android_index.is_file() or not sync_worker.is_file():
    fail("Android page or content sync worker is missing")
android_html = android_index.read_text(encoding="utf-8")
worker_source = sync_worker.read_text(encoding="utf-8")
if 'src="assets/profile-portrait-final.png"' not in android_html:
    fail("Android bundled page must display the local final PNG portrait")
if "assets/profile-portrait.webp" in worker_source:
    fail("Android content sync must not request the invalid legacy WebP portrait")
if "android-portfolio/app/src/main/assets/www/$path" not in worker_source:
    fail("Android sync worker must fetch the final portrait from the bundled source asset")
if portrait_url not in worker_source:
    fail("Android sync worker must rewrite the remote portrait URL for offline use")

print("PASS: portfolio HTML, metadata, structured data, local assets, anchors, accessibility hooks, and sitemap.")
