from pathlib import Path
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def field(article, name):
    tag = article.find(name)
    if tag:
        return tag.get_text().strip() or None
    return None


def parse_file(path):
    source = path.read_text(encoding="latin-1")
    document = BeautifulSoup(source, "html.parser")

    for article in document.find_all("reuters"):
        yield {
            "id": article["newid"],
            "title": field(article, "title"),
            "body": field(article, "body"),
            "dateline": field(article, "dateline"),
        }