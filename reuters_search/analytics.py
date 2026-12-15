from .search import es


def top_georeferences():
    response = es.search(
        index="reuters",
        size=0,
        aggs={
            "geo": {
                "nested": {"path": "georeferences"},
                "aggs": {
                    "places": {
                        "terms": {
                            "field": "georeferences.text",
                            "size": 10
                        },
                        "aggs": {
                            "documents": {"reverse_nested": {}},
                            "location": {
                                "geo_centroid": {
                                    "field": "georeferences.location"
                                }
                            }
                        }
                    }
                }
            }
        }
    )

    results = []

    for bucket in response["aggregations"]["geo"]["places"]["buckets"]:
        results.append({
            "place": bucket["key"],
            "count": bucket["documents"]["doc_count"],
            "mentions": bucket["doc_count"],
            "location": bucket["location"].get("location")
        })

    return results


def top_reuters_places():
    response = es.search(
        index="reuters",
        size=0,
        aggs={
            "places": {
                "terms": {"field": "places", "size": 10}
            }
        }
    )

    return response["aggregations"]["places"]["buckets"]


def temporal_histogram(text=""):
    query = {"match_all": {}}

    if text:
        query = {"multi_match": {
            "query": text,
            "fields": ["title", "content"]
        }}

    response = es.search(
        index="reuters",
        query=query,
        size=0,
        aggs={
            "dates": {
                "date_histogram": {
                    "field": "date",
                    "calendar_interval": "1d",
                    "format": "yyyy-MM-dd"
                }
            }
        }
    )

    results = []

    for bucket in response["aggregations"]["dates"]["buckets"]:
        results.append({
            "date": bucket["key_as_string"],
            "count": bucket["doc_count"]
        })

    return results
