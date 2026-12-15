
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

        predicted = list(extract_temporal(text, row["date"]))

        total += len(expected)

        remaining = []

        # First, match correctly normalized expressions.
        for item in expected:
            for i, p in enumerate(predicted):
                if (normalize(p["text"]) == normalize(item["text"])
                        and p["value"] == item["value"]
                        and p.get("end") == item.get("end")):

                    found += 1
                    correct += 1
                    predicted.pop(i)
                    break
            else:
                remaining.append(item)

        # Then, match detected expressions with incorrect values.
        for item in remaining:
            for i, p in enumerate(predicted):
                if normalize(p["text"]) == normalize(item["text"]):
                    found += 1
                    predicted.pop(i)
                    break

print("Expected expressions:", total)
print("Detected expressions:", found)
print("Correct normalizations:", correct)
print("Detection recall:", round(found / total, 4) if total else 0)
print("Normalization accuracy:", round(correct / found, 4) if found else 0)
print("Overall correctness:", round(correct / total, 4) if total else 0)
