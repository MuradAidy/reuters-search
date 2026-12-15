import calendar
import re
from datetime import datetime, timedelta

from .extractors.temporal import extract_temporal, nlp, MONTHS
from .extractors.geographic import extract_geographic


def process_temporal_range(time=""):
    time = time.strip().lower()

    if not time:
        return None

    week = re.fullmatch(r"last week of (\w+) (\d{4})", time)
    month_year = re.fullmatch(r"(\w+) (\d{4})", time)

    if week and week.group(1) in MONTHS:
        month = MONTHS[week.group(1)]
        year = int(week.group(2))
        end = datetime(year, month, calendar.monthrange(year, month)[1])
        start = end - timedelta(days=6)
        start = start.replace(hour=0, minute=0, second=0)
        end = end.replace(hour=23, minute=59, second=59)

        return start.isoformat(), end.isoformat()

    if month_year and month_year.group(1) in MONTHS:
        month = MONTHS[month_year.group(1)]
        year = int(month_year.group(2))
        start = datetime(year, month, 1)
        end = datetime(
            year,
            month,
            calendar.monthrange(year, month)[1],
            23,
            59,
            59
        )

        return start.isoformat(), end.isoformat()

    dates = extract_temporal(time, "1987-07-01T00:00:00")

    if not dates:
        return None

    date = dates[0]
    value = date["value"]

    if date.get("end"):
        start = datetime.fromisoformat(value)
        end = datetime.fromisoformat(date["end"]).replace(
            hour=23,
            minute=59,
            second=59
        )
    elif len(value) == 4:
        start = datetime(int(value), 1, 1)
        end = datetime(int(value), 12, 31, 23, 59, 59)
    elif len(value) == 7:
        year, month = map(int, value.split("-"))
        start = datetime(year, month, 1)
        end = datetime(
            year,
            month,
            calendar.monthrange(year, month)[1],
            23,
            59,
            59
        )
    else:
        start = datetime.fromisoformat(value)
        end = start.replace(hour=23, minute=59, second=59)

    return start.isoformat(), end.isoformat()


def process_query(text="", time="", place=""):
    date = None
    location = None
    time = time.strip().lower()

    if time:
        week = re.fullmatch(r"last week of (\w+) (\d{4})", time)
        month_year = re.fullmatch(r"(\w+) (\d{4})", time)

        if week and week.group(1) in MONTHS:
            month = MONTHS[week.group(1)]
            year = int(week.group(2))
            day = calendar.monthrange(year, month)[1]
            date = (datetime(year, month, day) - timedelta(days=3)).isoformat()

        elif month_year and month_year.group(1) in MONTHS:
            month = MONTHS[month_year.group(1)]
            year = int(month_year.group(2))
            date = datetime(year, month, 15).isoformat()

        else:
            dates = extract_temporal(time, "1987-07-01T00:00:00")

            if dates:
                date = dates[0]["value"]

                if len(date) == 4:
                    date += "-07-01"

                elif len(date) == 7:
                    date += "-15"

                date += "T00:00:00"

    if place:
        places = extract_geographic(nlp(place))

        if places:
            location = places[0]["location"]

    return text, date, location