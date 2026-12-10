import csv
from pathlib import Path

import geonamescache


GEOGRAPHIC_LABELS = ("GPE", "LOC", "FAC")

database = geonamescache.GeonamesCache()
config_dir = Path(__file__).resolve().parents[2] / "config"


def normalize_name(name):
    return " ".join(name.casefold().split())


country_codes = {}

for code, country in database.get_countries().items():
    country_codes[normalize_name(country["name"])] = code

country_codes.update({
    "usa": "US",
    "us": "US",
    "u.s.": "US",
    "united states of america": "US",
    "uk": "GB",
    "u.k.": "GB",
    "britain": "GB",
    "great britain": "GB",
})


country_locations = {}

with open(
    config_dir / "country_centroids.csv",
    encoding="utf-8-sig",
    newline="",
) as file:
    for row in csv.DictReader(file):
        code = row["ISO"].strip().upper()

        # Keep the first coordinate if the file repeats a country.
        if code not in country_locations:
            country_locations[code] = {
                "lat": float(row["latitude"]),
                "lon": float(row["longitude"]),
            }


cities_by_name = {}

for city in database.get_cities().values():
    name = normalize_name(city["name"])

    if name not in cities_by_name:
        cities_by_name[name] = []

    cities_by_name[name].append(city)


# Approximate Bahia coordinates retained from the existing code.
regions = {
    "bahia": {"lat": -12.29, "lon": -41.70},
}


def extract_geographic_entities(doc):
    places = []

    for entity in doc.ents:
        if entity.label_ in GEOGRAPHIC_LABELS:
            places.append({
                "text": entity.text,
                "label": entity.label_,
            })

    return places


def country_location(name):
    code = country_codes.get(normalize_name(name))
    return country_locations.get(code)


def city_location(name):
    candidates = cities_by_name.get(normalize_name(name), [])

    if not candidates:
        return None

    city = max(candidates, key=lambda item: item["population"])

    return {
        "lat": float(city["latitude"]),
        "lon": float(city["longitude"]),
    }


def region_location(name):
    return regions.get(normalize_name(name))


def geocode_place(name):
    key = normalize_name(name)

    # A recognized country must use its centroid, not a same-named city.
    if key in country_codes:
        return country_location(name)

    location = region_location(name)

    if location is not None:
        return location

    return city_location(name)


def extract_geographic(doc):
    results = []

    for place in extract_geographic_entities(doc):
        location = geocode_place(place["text"])

        if location is not None:
            results.append({
                "text": place["text"],
                "location": location,
            })

    return results