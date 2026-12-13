import json

from .embeddings import article_embedding
from .extractors.geographic import choose_geopoint
from .parser import DATA_DIR

INPUT_FILE = DATA_DIR / "enriched" / "reuters.jsonl"
MAPPING_FILE = DATA_DIR.parent / "config" / "index.json"


def read_enriched_articles(path):
    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                yield json.loads(line)


def read_mapping_fields(path):
    with path.open(encoding="utf-8") as file:
        mapping = json.load(file)
    return set(mapping["mappings"]["properties"])


def prepare_document(article, fields):
    if not article.get("id"):
        raise ValueError("Article is missing its Reuters ID")

    # The strict mapping only accepts fields defined in config/index.json.
    document = {}
    for key, value in article.items():
        if key in fields:
            document[key] = value

    point, source = choose_geopoint(article)
    document["geopoint"] = point
    document["geopoint_source"] = source
    document["content_vector"] = article_embedding(article)

    return document


if __name__ == "__main__":
    fields = read_mapping_fields(MAPPING_FILE)
    article = next(read_enriched_articles(INPUT_FILE), None)
    if article is None:
        raise SystemExit("No articles found in " + str(INPUT_FILE))

    document = prepare_document(article, fields)
    print("Article ID:", document["id"])
    print("Geopoint source:", document["geopoint_source"])
    print("Vector dimensions:", len(document["content_vector"]))