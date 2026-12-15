import json
import random
import csv

with open("data/enriched/reuters.jsonl", encoding="utf-8") as file:
    articles = [json.loads(line) for line in file]

random.seed(42)
sample = random.sample(articles, 50)

with open("evaluation/temporal_sample.csv", "w",
          encoding="utf-8-sig", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "id", "date", "title", "content",
        "manual_temporal"
    ])

    for article in sample:
        writer.writerow([
            article["id"],
            article["date"],
            article["title"],
            article["content"],
            ""
        ])

print("Articles selected:", len(sample))
print("Saved: evaluation/temporal_sample.csv")