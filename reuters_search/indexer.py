import argparse
import json
from itertools import islice

from elasticsearch import Elasticsearch
from elasticsearch.helpers import streaming_bulk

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


def read_mapping(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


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


def index_actions(articles, fields, index_name):
    for article in articles:
        document = prepare_document(article, fields)
        yield {
            "_index": index_name,
            "_id": document["id"],
            "_source": document,
        }


def main():
    parser = argparse.ArgumentParser(description="Index enriched Reuters articles")
    parser.add_argument("--index", required=True, help="Name of a new index")
    parser.add_argument("--url", default="http://127.0.0.1:9200")
    parser.add_argument("--limit", type=int, help="Index only the first N articles")
    args = parser.parse_args()

    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")

    mapping = read_mapping(MAPPING_FILE)
    fields = set(mapping["mappings"]["properties"])

    articles = read_enriched_articles(INPUT_FILE)
    if args.limit is not None:
        articles = islice(articles, args.limit)

    indexed = 0
    failed = 0

    with Elasticsearch(args.url, request_timeout=60) as client:
        client.indices.create(index=args.index, body=mapping)
        actions = index_actions(articles, fields, args.index)

        for ok, result in streaming_bulk(
            client, actions, chunk_size=100, raise_on_error=False
        ):
            if ok:
                indexed += 1
            else:
                failed += 1
                item = result["index"]
                print("Failed article:", item.get("_id"), item.get("error"))

        client.indices.refresh(index=args.index)

    print("Index:", args.index)
    print("Articles indexed:", indexed)
    print("Articles failed:", failed)

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()