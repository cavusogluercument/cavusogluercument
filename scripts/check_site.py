from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids, self.duplicates, self.missing_alt = [], set(), [], []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])
        if a.get("id"):
            if a["id"] in self.ids:
                self.duplicates.append(a["id"])
            self.ids.add(a["id"])
        if tag == "img" and "alt" not in a:
            self.missing_alt.append(a.get("src", "(unknown)"))

pages = {p: Page(p) for p in sorted(ROOT.glob("*.html"))}
assert pages, "No HTML pages found"
errors = []
for page, parsed in pages.items():
    errors.extend(f"{page.name}: duplicate ID {i}" for i in parsed.duplicates)
    errors.extend(f"{page.name}: missing image alt {i}" for i in parsed.missing_alt)
    for link in parsed.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (page.parent / unquote(url.path)).resolve() if url.path else page
        if not target.exists():
            errors.append(f"{page.name}: missing {link}")
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append(f"{page.name}: missing fragment {link}")
for page in pages:
    if page.name.startswith("project-") and not page.name.endswith(".tr.html"):
        if page.with_name(page.stem + ".tr.html") not in pages:
            errors.append(f"{page.name}: missing Turkish counterpart")
# Verify SEO metadata against the bilingual sitemap.
import json
import re
import xml.etree.ElementTree as ET

BASE = "https://cavusogluercument.github.io/cavusogluercument/"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
entries = ET.parse(ROOT / "sitemap.xml").getroot().findall("s:url", NS)
locations = [e.findtext("s:loc", namespaces=NS) for e in entries]
expected = {BASE + ("" if p.name == "index.html" else p.name) for p in pages}
if set(locations) != expected or len(locations) != len(expected):
    errors.append("Sitemap URL coverage or uniqueness mismatch")
for page in pages:
    html = page.read_text(encoding="utf-8")
    canonical = BASE + ("" if page.name == "index.html" else page.name)
    if f'<link rel="canonical" href="{canonical}">' not in html:
        errors.append(f"{page.name}: missing or incorrect canonical")
    stem = page.name.removesuffix(".html").removesuffix(".tr")
    en = BASE + ("" if stem == "index" else stem + ".html")
    tr = BASE + stem + ".tr.html"
    for lang, target in (("en", en), ("tr", tr), ("x-default", en)):
        if f'<link rel="alternate" hreflang="{lang}" href="{target}">' not in html:
            errors.append(f"{page.name}: incorrect {lang} alternate")
    if page.name in ("index.html", "index.tr.html"):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        try:
            types = {item["@type"] for block in blocks for item in json.loads(block)["@graph"]}
            if not {"Person", "WebSite", "ProfilePage"} <= types:
                errors.append(f"{page.name}: missing profile schema types")
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f"{page.name}: invalid JSON-LD: {exc}")

if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked local links, fragments, IDs, image alt attributes project translations, sitemap, canonical URLs, language alternates and JSON-LD in {len(pages)} HTML pages")
