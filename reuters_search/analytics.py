from .search import es
from .query import process_query, process_temporal_range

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


def temporal_histogram(text="", time="", place=""):
    text, _, location = process_query(text, time, place)
    date_range = process_temporal_range(time)
    filters = []

    if text:
        filters.append({
            "multi_match": {
                "query": text,
                "fields": ["title", "content"]
            }
        })

    if date_range:
        filters.append({
            "range": {
                "date": {
                    "gte": date_range[0],
                    "lte": date_range[1]
                }
            }
        })

    if location:
        filters.append({
            "geo_distance": {
                "distance": "500km",
                "geopoint": location
            }
        })

    response = es.search(
        index="reuters",
        query={"bool": {"filter": filters}},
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
