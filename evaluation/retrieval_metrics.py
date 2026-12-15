import csv
import math
from collections import defaultdict

judgments = {}
rankings = defaultdict(list)

with open("evaluation/judgments_annotated.csv", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        key = (row["query_id"], row["article_id"])
        judgments[key] = int(row["relevance"])

with open("evaluation/rankings.csv", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        key = (row["query_id"], row["mode"])
        rankings[key].append((int(row["rank"]), row["article_id"]))


def precision_at_10(scores):
    return sum(score > 0 for score in scores[:10]) / 10


def average_precision(scores, total_relevant):
    found = 0
    total = 0

    for rank, score in enumerate(scores, 1):
        if score > 0:
            found += 1
            total += found / rank

    return total / total_relevant if total_relevant else 0


def dcg(scores):
    return sum(
        (2 ** score - 1) / math.log2(rank + 1)
        for rank, score in enumerate(scores[:10], 1)
    )


results = defaultdict(list)

for (query, mode), articles in rankings.items():
    articles.sort()

    scores = [
        judgments[(query, article_id)]
        for rank, article_id in articles
    ]

    ideal = sorted([
        score for (q, article_id), score in judgments.items()
        if q == query
    ], reverse=True)

    total_relevant = sum(score > 0 for score in ideal)

    precision = precision_at_10(scores)
    ap = average_precision(scores, total_relevant)
    ndcg = dcg(scores) / dcg(ideal) if dcg(ideal) else 0

    results[mode].append((precision, ap, ndcg))

    print(query, mode, round(precision, 4),
          round(ap, 4), round(ndcg, 4))


print("\n=== FINAL RESULTS ===")
print(f"{'Mode':<20} {'P@10':>8} {'MAP':>8} {'nDCG@10':>8}")

for mode, values in results.items():
    p = sum(v[0] for v in values) / len(values)
    m = sum(v[1] for v in values) / len(values)
    n = sum(v[2] for v in values) / len(values)

    print(f"{mode:<20} {p:>8.4f} {m:>8.4f} {n:>8.4f}")