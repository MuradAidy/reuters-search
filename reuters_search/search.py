from elasticsearch import Elasticsearch
from .embeddings import generate_embedding

es = Elasticsearch("http://localhost:9200")

MODES = ["bm25", "bm25_semantic", "bm25_time_geo", "hybrid"]


def build_query(text="", date=None, location=None, mode="hybrid"):
    query = {"match_all": {}}
    functions = []
    
    if text:
       query = {"multi_match": {
        "query": text,
        "fields": ["title^3", "content"],
        "type": "cross_fields",
        "operator": "and"
    }}

    if text and mode in ["bm25_semantic", "hybrid"]:
        functions.append({
            "filter": {"exists": {"field": "content_vector"}},
            "script_score": {
                "script": {
                    "source": "Math.max(0, cosineSimilarity(params.v, 'content_vector'))",
                    "params": {"v": generate_embedding(text)}
                }
            },
            "weight": 10
        })

    if mode in ["bm25_time_geo", "hybrid"]:
        if date:
            functions.append({
                "gauss": {"date": {"origin": date, "scale": "7d"}},
                "weight": 15
            })

        if location:
            functions.append({
                "filter": {"exists": {"field": "geopoint"}},
                "gauss": {"geopoint": {
                    "origin": location,
                    "scale": "500km"
                }},
                "weight": 15
            })

    if functions:
        if text:
            query = {"bool": {
                "should": [query],
                "minimum_should_match": 0
            }}

        query = {"function_score": {
            "query": query,
            "functions": functions,
            "score_mode": "sum",
            "boost_mode": "sum"
        }}

    return query


def search_articles(text="", date=None, location=None,
                    mode="hybrid", size=10):

    response = es.search(
        index="reuters",
        query=build_query(text, date, location, mode),
        size=size,
        source_excludes=["content_vector"]
    )

    results = []

    for hit in response["hits"]["hits"]:
        article = hit["_source"]
        article["score"] = hit["_score"]
        results.append(article)

    return results