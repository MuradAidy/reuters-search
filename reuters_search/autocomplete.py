import argparse

from elasticsearch import Elasticsearch


def suggest_titles(client, index_name, text, limit=5):
    text = text.strip()
    if len(text) < 3:
        return []

    query = {
        "bool": {
            "should": [
                {
                    "match": {
                        "title.autocomplete": {
                            "query": text,
                            "operator": "and",
                            "boost": 3,
                        }
                    }
                },
                {
                    "match": {
                        "title": {
                            "query": text,
                            "operator": "and",
                            "fuzziness": "AUTO",
                        }
                    }
                },
            ],
            "minimum_should_match": 1,
        }
    }

    response = client.search(
        index=index_name,
        body={
            "query": query,
            "size": limit,
            "_source": ["title"],
            "collapse": {"field": "title.keyword"},
        },
    )

    return [hit["_source"]["title"] for hit in response["hits"]["hits"]]


def main():
    parser = argparse.ArgumentParser(description="Suggest Reuters article titles")
    parser.add_argument("text", help="Text typed by the user")
    parser.add_argument("--index", required=True, help="Existing Reuters index")
    parser.add_argument("--url", default="http://127.0.0.1:9200")
    args = parser.parse_args()

    with Elasticsearch(args.url, request_timeout=15) as client:
        titles = suggest_titles(client, args.index, args.text)

    if not titles:
        print("No suggestions found.")
    else:
        for title in titles:
            print(title)


if __name__ == "__main__":
    main()
