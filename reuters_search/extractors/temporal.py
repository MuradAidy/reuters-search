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

month_names = "|".join(MONTHS)

early_pattern = rf"\bearly\s+({month_names})\b"
week_pattern = rf"\b(?:the\s+)?week\s+ended\s+({month_names})\.?\s+(\d{{1,2}})\b"

last_week_pattern = re.compile(
    rf"\blast\s+week\s+of\s+({month_names})\s+(\d{{4}})\b",
    re.IGNORECASE,
)


def last_week_of_month(text):
    match = last_week_pattern.fullmatch(text.strip())
    if not match:
        return None

    month = MONTHS[match.group(1).lower()]
    year = int(match.group(2))
    if year == 0:
        return None

    last_day = calendar.monthrange(year, month)[1]
    end = datetime(year, month, last_day).date()
    start = end - timedelta(days=6)

    return {"text": match.group(), "value": start.isoformat(), "end": end.isoformat()}


def extract_temporal(text, publication_date):
    if not text:
        return []

    article_date = datetime.fromisoformat(publication_date)
    results = []

    for match in last_week_pattern.finditer(text):
        expression = last_week_of_month(match.group())
        if expression is not None:
            results.append(expression)

    text = last_week_pattern.sub(" ", text)

    for match in re.finditer(early_pattern, text, re.IGNORECASE):
        month = MONTHS[match.group(1).lower()]
        date = article_date.replace(month=month, day=5)

        results.append({
            "text": match.group(),
            "value": date.date().isoformat()
        })

    text = re.sub(early_pattern, " ", text, flags=re.IGNORECASE)

    for match in re.finditer(week_pattern, text, re.IGNORECASE):
        month = MONTHS[match.group(1).lower()]
        day = int(match.group(2))

        try:
            end = article_date.replace(month=month, day=day)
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

        expression = entity.text.lower().strip().rstrip(".")

        if expression in MONTHS:
            value = f"{article_date.year}-{MONTHS[expression]:02d}"

        elif expression == "last year":
            value = str(article_date.year - 1)

        elif expression == "this year":
            value = str(article_date.year)

        elif expression == "next year":
            value = str(article_date.year + 1)

        elif expression.isdigit():
            if len(expression) != 4:
                continue
            value = expression

        else:
            parsed = dateparser.parse(
                entity.text,
                languages=["en"],
                settings={"RELATIVE_BASE": article_date}
            )

            if parsed is None:
                continue

            value = parsed.date().isoformat()

        results.append({"text": entity.text, "value": value})

    return results