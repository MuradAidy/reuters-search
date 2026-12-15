import json
import random

from reuters_search.extractors.geographic import (
    countries, cities, locations
)

with open("data/enriched/reuters.jsonl", encoding="utf-8") as file:
    articles = [json.loads(line) for line in file]

random.seed(42)
sample = random.sample(articles, 500)

tp = 0
fp = 0
fn = 0


def get_country(place):
    name = place["text"].lower()

    if name in countries:
        return countries[name]

    point = place["location"]

    for city in cities.get(name, []):
        if city["latitude"] == point["lat"] and city["longitude"] == point["lon"]:
            return city["countrycode"]

    if name == "bahia":
        return "BR"

    return None


for article in sample:
    actual = set()
    predicted = set()

    for place in article["places"]:
        code = countries.get(place.lower().replace("-", " "))

        if code:
            actual.add(code)
        else:
            actual.add(place.lower())

    for place in article["georeferences"]:
        code = get_country(place)

        if code:
            predicted.add(code)

    tp += len(actual & predicted)
    fp += len(predicted - actual)
    fn += len(actual - predicted)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

print("Articles evaluated:", len(sample))
print("True Positives:", tp)
print("False Positives:", fp)
print("False Negatives:", fn)
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-score:", round(f1, 4))