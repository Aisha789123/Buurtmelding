"""Regels voor meldingen: welke categorieën, welke statussen, en of een plek in Amsterdam ligt."""

CATEGORIES = {
    "afval": "Afval of grofvuil",
    "verlichting": "Straatverlichting kapot",
    "weg": "Gat in de weg of stoep",
    "graffiti": "Graffiti",
    "overig": "Iets anders",
}

# Van welke status mag je naar welke status. Een afgehandelde melding kan weer
# heropend worden als de bewoner zegt dat het niet is opgelost.
TRANSITIONS = {
    "nieuw": ["in_behandeling", "afgewezen"],
    "in_behandeling": ["afgehandeld"],
    "afgehandeld": ["heropend"],
    "heropend": ["in_behandeling"],
    "afgewezen": [],
}

# Ongeveer de rand van de gemeente Amsterdam (inclusief Weesp en Zuidoost).
# Een rechthoek is niet precies, maar goed genoeg om rare invoer tegen te houden.
AMSTERDAM_BOX = {"lat_min": 52.27, "lat_max": 52.44, "lng_min": 4.72, "lng_max": 5.08}


def in_amsterdam(lat, lng):
    box = AMSTERDAM_BOX
    return box["lat_min"] <= lat <= box["lat_max"] and box["lng_min"] <= lng <= box["lng_max"]


def validate_new(data):
    errors = []

    if data.get("category") not in CATEGORIES:
        errors.append("Kies een categorie")

    description = (data.get("description") or "").strip()
    if len(description) < 10:
        errors.append("Beschrijf het probleem in minimaal 10 tekens")
    if len(description) > 500:
        errors.append("Beschrijving mag maximaal 500 tekens zijn")

    try:
        lat, lng = float(data.get("lat")), float(data.get("lng"))
        if not in_amsterdam(lat, lng):
            errors.append("Deze plek ligt niet in Amsterdam")
    except (TypeError, ValueError):
        errors.append("Klik op de kaart om de plek aan te geven")

    return errors


def can_change(current, new):
    return new in TRANSITIONS.get(current, [])
