import json
from collections import Counter

from .parser import DATA_DIR, parse_file
from .extractors.temporal import extract_temporal, nlp
from .extractors.geographic import extract_geographic


def read_articles():
    missing = Counter()
    for path in sorted(DATA_DIR.rglob("reut2-*.sgm")):
        yield from parse_file(path, missing)


def enrich_article(article):
    title = article["title"] or ""
    content = article["content"] or ""

    text = content
    if title and title != content:
        text = title + "\n" + content

    article["temporal_expressions"] = extract_temporal(text, article["date"])
    article["georeferences"] = extract_geographic(nlp(text))

    return article


if __name__ == "__main__":
    output = DATA_DIR / "enriched" / "reuters.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with output.open("w", encoding="utf-8") as file:
        for article in read_articles():
            result = enrich_article(article)
            file.write(json.dumps(result, ensure_ascii=False) + "\n")
            count += 1

    print("Articles saved:", count)
    print("File:", output)