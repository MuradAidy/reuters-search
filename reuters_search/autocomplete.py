from .search import es


def autocomplete(text):
    text = text.strip()

    if len(text) < 3:
        return []

    titles = []

    for fuzziness in [0, "AUTO"]:
        response = es.search(
            index="reuters",
            query={"match": {
                "title.autocomplete": {
                    "query": text,
                    "operator": "and",
                    "fuzziness": fuzziness
                }
            }},
            size=10,
            source=["title"]
        )

        for hit in response["hits"]["hits"]:
            title = hit["_source"]["title"]

            if title not in titles:
                titles.append(title)

            if len(titles) == 10:
                return titles

    return titles