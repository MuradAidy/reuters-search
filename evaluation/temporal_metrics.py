import csv
import json

from reuters_search.extractors.temporal import extract_temporal


def normalize(text):
    return " ".join(text.lower().split()).rstrip(".")


total = 0
found = 0
correct = 0

with open("evaluation/temporal_annotated.csv",
          encoding="utf-8-sig") as file:

    for row in csv.DictReader(file):
        expected = json.loads(row["manual_temporal"])

        text = row["content"]

        if row["title"] and row["title"] != text:
            text = row["title"] + "\n" + text

        predicted = extract_temporal(text, row["date"])

        for item in expected:
            total += 1

            matches = [
                p for p in predicted
                if normalize(p["text"]) == normalize(item["text"])
            ]

            if matches:
                found += 1

                for p in matches:
                    if (p["value"] == item["value"]
                            and p.get("end") == item.get("end")):
                        correct += 1
                        break

print("Expected expressions:", total)
print("Detected expressions:", found)
print("Correct normalizations:", correct)
print("Detection recall:", round(found / total, 4))
print("Normalization accuracy:", round(correct / found, 4) if found else 0)
print("Overall correctness:", round(correct / total, 4))