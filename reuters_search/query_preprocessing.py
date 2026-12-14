import re
from calendar import monthrange
from datetime import date

from .extractors.geographic import (
    cities,
    city_location,
    countries,
    country_location,
    region_location,
)
from .extractors.temporal import MONTHS, extract_temporal, last_week_of_month


def clean_text(value):
    if not value:
        return ""

    words = value.split()
    return " ".join(words)


def date_range(value):
    if re.fullmatch(r"\d{4}", value):
        year = int(value)
        start = date(year, 1, 1)
        end = date(year, 12, 31)
    elif re.fullmatch(r"\d{4}-\d{2}", value):
        year, month = map(int, value.split("-"))
        start = date(year, month, 1)
        end = date(year, month, monthrange(year, month)[1])
    else:
        start = date.fromisoformat(value)
        end = start

    return {"start": start.isoformat(), "end": end.isoformat()}


def normalize_time(value, reference_date=None):
    if not value:
        return None

    last_week = last_week_of_month(value)
    if last_week:
        return {"start": last_week["value"], "end": last_week["end"]}

    if re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", value):
        return date_range(value)

    parts = value.lower().split()
    if len(parts) == 2 and parts[0] in MONTHS and re.fullmatch(r"\d{4}", parts[1]):
        return date_range(f"{parts[1]}-{MONTHS[parts[0]]:02d}")

    if reference_date is None:
        raise ValueError("Use an explicit date or provide a reference date")

    expressions = extract_temporal(value, reference_date)
    if len(expressions) != 1:
        raise ValueError(f"Could not resolve one time expression from: {value}")

    expression = expressions[0]
    result = date_range(expression["value"])
    if expression.get("end"):
        result["end"] = date.fromisoformat(expression["end"]).isoformat()
    return result


def normalize_place(value):
    if not value:
        return None

    point = region_location(value)
    if point is not None:
        return point

    city, separator, country = value.partition(",")
    if separator:
        code = countries.get(country.strip().lower())
        point = city_location(city.strip(), code) if code else None
    else:
        point = country_location(value)
        if point is None:
            matches = cities.get(value.lower(), [])
            if len({match["countrycode"] for match in matches}) > 1:
                raise ValueError(f"Ambiguous place: {value}. Use 'City, Country'.")
            point = city_location(value)

    if point is None:
        raise ValueError(f"Could not resolve place: {value}")
    return point


def preprocess_query(text=None, time=None, place=None, reference_date=None):
    return {
        "text": clean_text(text),
        "time": normalize_time(clean_text(time), reference_date),
        "place": normalize_place(clean_text(place)),
    }
