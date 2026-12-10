GEOGRAPHIC_LABELS = ("GPE", "LOC", "FAC")


def extract_geographic_entities(doc):
    places = []

    for entity in doc.ents:
        if entity.label_ in GEOGRAPHIC_LABELS:
            places.append({
                "text": entity.text,
                "label": entity.label_,
            })

    return places
