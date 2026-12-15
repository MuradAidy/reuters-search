import csv
from pathlib import Path
from collections import Counter
import geonamescache

db = geonamescache.GeonamesCache()
config = Path(__file__).resolve().parents[2] / "config"

countries = {
    c["name"].lower(): code
    for code, c in db.get_countries().items()
}

countries.update({
    "usa": "US", "u.s.": "US",
    "uk": "GB", "britain": "GB"
})

regions = {
    "bahia": {"lat": -12.29, "lon": -41.70},
    "persian gulf": {"lat": 26.5, "lon": 52.0}
}

locations = {}

with open(config / "country_centroids.csv", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        locations[row["ISO"]] = {
            "lat": float(row["latitude"]),
            "lon": float(row["longitude"])
        }

cities = {}

for city in db.get_cities().values():
    cities.setdefault(city["name"].lower(), []).append(city)


def country_location(name):
    return locations.get(countries.get(name.lower()))


def city_location(name, country=None):
    matches = cities.get(name.lower(), [])

    if country:
        matches = [c for c in matches if c["countrycode"] == country]

    if matches:
        city = max(matches, key=lambda c: c["population"])
        return {"lat": city["latitude"], "lon": city["longitude"]}


def find_country_code(doc):
    codes = {
        countries[e.text.lower()]
        for e in doc.ents
        if e.label_ == "GPE" and e.text.lower() in countries
    }

    return codes.pop() if len(codes) == 1 else None


def extract_geographic(doc):
    results = []
    country = find_country_code(doc)

    name = doc.text.strip().lower()

    if name in regions:
        return [{"text": doc.text, "location": regions[name]}]

    for entity in doc.ents:
        if entity.label_ in ("GPE", "LOC", "FAC"):
            name = entity.text.lower()

            location = (country_location(name)
                        or regions.get(name)
                        or city_location(name, country))

            if location:
                results.append({
                    "text": entity.text,
                    "location": location
                })

    return results


def choose_geopoint(article):
    from .temporal import nlp

    city = (article.get("dateline") or "").split(",")[0].strip()
    location = city_location(city)

    if location:
        return location, "dateline"

    places = extract_geographic(nlp(article.get("body") or ""))

    if places:
        points = [(p["location"]["lat"], p["location"]["lon"])
                  for p in places]

        lat, lon = Counter(points).most_common(1)[0][0]
        return {"lat": lat, "lon": lon}, "body"

    places = article.get("places") or []

    if places:
        location = country_location(places[0].replace("-", " "))

        if location:
            return location, "places"

    return None, "none"