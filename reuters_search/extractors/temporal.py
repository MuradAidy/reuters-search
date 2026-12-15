import calendar
import re
from datetime import datetime, timedelta
import dateparser
import spacy

nlp = spacy.load("en_core_web_lg")

MONTHS = {}

for i in range(1, 13):
    MONTHS[calendar.month_name[i].lower()] = i
    MONTHS[calendar.month_abbr[i].lower()] = i

MONTHS["sept"] = 9

months = "|".join(MONTHS)
early_pattern = rf"\bearly\s+({months})\b"
week_pattern = rf"\b(?:the\s+)?week\s+ended\s+({months})\.?\s+(\d{{1,2}})\b"


def extract_temporal(text, publication_date):
    if not text:
        return []

    base = datetime.fromisoformat(publication_date)
    results = []

    for match in re.finditer(early_pattern, text, re.IGNORECASE):
        month = MONTHS[match.group(1).lower()]
        date = base.replace(month=month, day=5)

        results.append({
            "text": match.group(),
            "value": date.date().isoformat()
        })

    text = re.sub(early_pattern, " ", text, flags=re.IGNORECASE)

    for match in re.finditer(week_pattern, text, re.IGNORECASE):
        month = MONTHS[match.group(1).lower()]
        day = int(match.group(2))

        try:
            end = base.replace(month=month, day=day)
        except ValueError:
            continue

        start = end - timedelta(days=6)

        results.append({
            "text": match.group(),
            "value": start.date().isoformat(),
            "end": end.date().isoformat()
        })

    text = re.sub(week_pattern, " ", text, flags=re.IGNORECASE)

    for entity in nlp(text).ents:
        if entity.label_ != "DATE":
            continue

        name = entity.text.lower().strip().rstrip(".")

        if name in MONTHS:
            value = f"{base.year}-{MONTHS[name]:02d}"

        elif name in ["last year", "this year", "next year"]:
            years = {"last year": -1, "this year": 0, "next year": 1}
            value = str(base.year + years[name])

        elif name.isdigit():
            if len(name) != 4:
                continue
            value = name

        else:
            parsed = dateparser.parse(
                entity.text,
                languages=["en"],
                settings={"RELATIVE_BASE": base}
            )

            if not parsed:
                continue

            value = parsed.date().isoformat()

        results.append({"text": entity.text, "value": value})

    return results