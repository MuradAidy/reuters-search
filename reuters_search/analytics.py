import argparse
import json
from datetime import date, timedelta

from elasticsearch import Elasticsearch


def top_places(client, index_name):
    groups = {
        "mentions": {
            "nested": {"path": "georeferences"},
            "aggs": {
                "names": {
                    "terms": {
                        "field": "georeferences.text",
                        "size": 10,
                        "order": {"articles": "desc"},
                    },
                    "aggs": {
                        "articles": {"reverse_nested": {}},
                        "center": {
                            "geo_centroid": {"field": "georeferences.location"}
                        },
                    },
                }
            },
        }
    }

    response = client.search(index=index_name, body={"size": 0, "aggs": groups})
    buckets = response["aggregations"]["mentions"]["names"]["buckets"]

    places = []
    for bucket in buckets:
        places.append({
            "name": bucket["key"],
            "document_count": bucket["articles"]["doc_count"],
            "mention_count": bucket["doc_count"],
            "location": bucket["center"].get("location"),
        })

    return places


def timeline_query(normalized, radius_km):
    filters = [{"exists": {"field": "date"}}]
    text = normalized.get("text")
    period = normalized.get("time")
    place = normalized.get("place")

    if text:
        filters.append({
            "multi_match": {
                "query": text,
                "fields": ["title", "content"],
                "operator": "and",
            }
        })

    if period:
        next_day = date.fromisoformat(period["end"]) + timedelta(days=1)
        filters.append({
            "range": {
                "date": {
                    "gte": period["start"] + "T00:00:00",
                    "lt": next_day.isoformat() + "T00:00:00",
                }
            }
        })

    if place:
        filters.append({
            "geo_distance": {"distance": f"{radius_km}km", "geopoint": place}
        })

    return {"bool": {"filter": filters}}


def daily_histogram(client, index_name, normalized=None, radius_km=500):
    response = client.search(
        index=index_name,
        body={
            "size": 0,
            "query": timeline_query(normalized or {}, radius_km),
            "aggs": {
                "days": {
                    "date_histogram": {
                        "field": "date",
                        "calendar_interval": "1d",
                        "time_zone": "UTC",
                        "format": "yyyy-MM-dd",
                        "min_doc_count": 0,
                    }
                }
            },
        },
    )

    days = []
    for bucket in response["aggregations"]["days"]["buckets"]:
        days.append({"date": bucket["key_as_string"], "count": bucket["doc_count"]})

    return {"total": sum(day["count"] for day in days), "days": days}


def main():
    parser = argparse.ArgumentParser(description="Reuters geographic and temporal analytics")
    parser.add_argument("mode", choices=["places", "timeline"])
    parser.add_argument("--index", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:9200")
    parser.add_argument("--text")
    parser.add_argument("--time")
    parser.add_argument("--place")
    parser.add_argument("--reference-date")
    args = parser.parse_args()

    with Elasticsearch(args.url, request_timeout=30) as client:
        if args.mode == "places":
            result = top_places(client, args.index)
        else:
            normalized = None
            if args.text or args.time or args.place:
                from .query_preprocessing import preprocess_query

                normalized = preprocess_query(
                    args.text, args.time, args.place, args.reference_date
                )
            result = daily_histogram(client, args.index, normalized)

    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
