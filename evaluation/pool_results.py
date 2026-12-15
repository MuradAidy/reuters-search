import csv

from .queries import QUERIES
from reuters_search.search import search_articles, MODES
from reuters_search.query import process_query

with open("evaluation/rankings.csv", "w",
          encoding="utf-8-sig", newline="") as ranks_file, \
     open("evaluation/judgments.csv", "w",
          encoding="utf-8-sig", newline="") as judgments_file:

    ranks = csv.writer(ranks_file)
    judgments = csv.writer(judgments_file)

    ranks.writerow(["query_id", "mode", "rank", "article_id"])

    judgments.writerow([
        "query_id", "text", "time", "place",
        "article_id", "title", "date", "content", "relevance"
    ])

    total = 0

    for i, query in enumerate(QUERIES, 1):
        query_id = f"Q{i}"
        processed = process_query(*query)
        pool = {}

        for mode in MODES:
            results = search_articles(*processed, mode=mode, size=20)

            for rank, article in enumerate(results, 1):
                article_id = article["id"]

                ranks.writerow([query_id, mode, rank, article_id])
                pool[article_id] = article

        for article_id in sorted(pool):
            article = pool[article_id]

            judgments.writerow([
                query_id, *query, article_id,
                article["title"], article["date"],
                article["content"], ""
            ])

        total += len(pool)
        print(query_id, ":", len(pool), "unique articles")

print("Total judgments needed:", total)
print("Pooling completed.")