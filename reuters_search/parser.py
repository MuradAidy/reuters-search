from pathlib import Path
from datetime import datetime
from collections import Counter
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def field(article, name):
    tag = article.find(name)
    if tag:
        return tag.get_text().strip() or None
    return None


def labels(article, name):
    group = article.find(name)
    if group:
        return [item.get_text(strip=True) for item in group.find_all("d")]
    return []


def authors(byline):
    if not byline:
        return []
    name = byline.split(",")[0].strip()
    if name.lower().startswith("by "):
        name = name[3:].strip()
    if not name or name.lower() == "reuters":
        return []
    first, space, last = name.partition(" ")
    return [{"first_name": first, "last_name": last.strip() or None, "email": None}]


def publication_date(value):
    parts = value.split()
    day = datetime.strptime(parts[0], "%d-%b-%Y").date()
    clock = "00:00:00"
    if len(parts) > 1:
        try:
            clock = datetime.strptime(parts[1].split(".")[0], "%H:%M:%S").strftime("%H:%M:%S")
        except ValueError:
            print("Invalid publication time, using midnight:", value)
    return f"{day}T{clock}"


def parse_file(path, missing):
    source = path.read_text(encoding="latin-1")
    for code in range(32):
        if code not in (9, 10, 13):
            source = source.replace(chr(code), "").replace(f"&#{code};", "")

    document = BeautifulSoup(source, "html.parser")
    for article in document.find_all("reuters"):
        title = field(article, "title")
        body = field(article, "body")
        dateline = field(article, "dateline")
        for key, value in [("title", title), ("body", body), ("dateline", dateline)]:
            if value is None:
                missing[key] += 1

        content = body
        text = article.find("text")
        if body is None and text:
            if text.get("type") == "BRIEF":
                content = title
            elif text.get("type") == "UNPROC":
                content = text.get_text().strip() or None

        yield {
            "id": article["newid"], "title": title, "body": body, "content": content,
            "date": publication_date(field(article, "date")), "dateline": dateline,
            "places": labels(article, "places"), "topics": labels(article, "topics"),
            "authors": authors(field(article, "author")),
        }


if __name__ == "__main__":
    files = sorted(DATA_DIR.rglob("reut2-*.sgm"))
    if not files:
        raise SystemExit("No Reuters files found in " + str(DATA_DIR))
    missing = Counter()
    total = 0
    for path in files:
        for article in parse_file(path, missing):
            total += 1
    print("Files read:", len(files))
    print("Total articles:", total)
    for key in ("title", "body", "dateline"):
        print("Missing", key, "=", missing[key])