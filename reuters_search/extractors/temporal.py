from datetime import datetime

import dateparser
import spacy


nlp = spacy.load("en_core_web_lg")


def extract_temporal(text, publication_date):
    if not text:
        return []

    article_date = datetime.fromisoformat(publication_date)
    settings = {"RELATIVE_BASE": article_date}
    results = []

    for entity in nlp(text).ents:
        if entity.label_ != "DATE":
            continue

        parsed = dateparser.parse(
            entity.text,
            languages=["en"],
            settings=settings,
        )

        if parsed is None:
            continue

        results.append({
            "text": entity.text,
            "value": parsed.date().isoformat(),
        })

    return results