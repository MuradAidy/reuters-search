import calendar
import re
from datetime import datetime, timedelta

from .extractors.temporal import extract_temporal, nlp, MONTHS
from .extractors.geographic import extract_geographic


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