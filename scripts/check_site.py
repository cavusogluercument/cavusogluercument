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
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked local links, fragments, IDs, image alt attributes and project translations in {len(pages)} HTML pages")
