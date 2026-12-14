import csv
from pathlib import Path
from collections import Counter
import geonamescache

database = geonamescache.GeonamesCache()
config = Path(__file__).resolve().parents[2] / "config"

countries = {}

for code, country in database.get_countries().items():
    countries[country["name"].lower()] = code

countries.update({
    "usa": "US",
    "u.s.": "US",
    "uk": "GB",
    "britain": "GB",
})

locations = {}

with open(config / "country_centroids.csv", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        locations[row["ISO"]] = {
            "lat": float(row["latitude"]),
            "lon": float(row["longitude"])
        }

cities = {}

for city in database.get_cities().values():
    cities.setdefault(city["name"].lower(), []).append(city)


def region_location(name):
    if name.strip().lower() == "persian gulf":
        # Representative point from GeoNames record 235616 (CC BY 4.0).
        # https://www.geonames.org/235616/persian-gulf.html
        return {"lat": 27.0, "lon": 51.0}
    return None


def country_location(name):
    return locations.get(countries.get(name.lower()))


def city_location(name, country=None):
    matches = cities.get(name.lower(), [])

    if country:
        matches = [c for c in matches if c["countrycode"] == country]

    if not matches:
        return None

    city = max(matches, key=lambda c: c["population"])

    return {"lat": city["latitude"], "lon": city["longitude"]}


def find_country_code(doc):
    codes = set()

    for entity in doc.ents:
        code = countries.get(entity.text.lower())

        if entity.label_ == "GPE" and code:
            codes.add(code)

    if len(codes) == 1:
        return codes.pop()

    return None


def extract_geographic(doc):
    results = []
    country = find_country_code(doc)

    for i, entity in enumerate(doc.ents):
        if entity.label_ not in ("GPE", "LOC", "FAC"):
            continue

        name = entity.text.lower()
        code = country

        if i + 1 < len(doc.ents):
            following = doc.ents[i + 1]
            between = doc.text[entity.end_char:following.start_char]

            if between.strip() == ",":
                code = countries.get(following.text.lower(), code)

        if name in countries:
            location = country_location(name)
        elif name == "bahia":
            location = {"lat": -12.29, "lon": -41.70}
        else:
            location = region_location(name)
            if location is None:
                location = city_location(name, code)

        if location:
            results.append({
                "text": entity.text,
                "location": location
            })

    return results

def choose_geopoint(article):
    dateline = article.get("dateline")

    if dateline:
        city = dateline.split(",")[0].strip()
        location = city_location(city)

        if location:
            return location, "dateline"

    body = article.get("body")

    if body:
        from .temporal import nlp

        places = extract_geographic(nlp(body))
        locations = []

        for place in places:
            loc = place["location"]
            locations.append((loc["lat"], loc["lon"]))

        if locations:
            lat, lon = Counter(locations).most_common(1)[0][0]
            return {"lat": lat, "lon": lon}, "body"

    places = article.get("places")

    if places:
        name = places[0].replace("-", " ")
        location = country_location(name)

        if location:
            return location, "places"

    return None, "none"