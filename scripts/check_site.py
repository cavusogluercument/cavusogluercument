from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.links.append(value)

errors = []
pages = sorted(ROOT.glob("*.html"))
assert pages, "No HTML pages found"
for page in pages:
    parser = Links()
    parser.feed(page.read_text(encoding="utf-8"))
    for link in parser.links:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        target = page.parent / unquote(url.path)
        if not target.exists():
            errors.append(f"{page.name}: missing {link}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked local links in {len(pages)} HTML pages")
