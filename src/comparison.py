"""comparison.py - compare two phones, one feature at a time."""

MINIMUM_OPINIONS = 10    # with fewer opinions we do not name a winner
SIMILAR = 5              # a difference below 5 points counts as "Similar"


def percent(good, bad):
    """Positive share: 30 good and 10 bad reviews = 75"""
    return round(100 * good / (good + bad)) if good + bad else None


def winner(a, b):
    """a and b are (good, bad) counts."""
    if sum(a) < MINIMUM_OPINIONS or sum(b) < MINIMUM_OPINIONS:
        return "Too few opinions"
    difference = percent(*a) - percent(*b)
    if abs(difference) < SIMILAR:
        return "Similar"
    return "Phone A" if difference > 0 else "Phone B"


def compare(database, phone_a, phone_b, features):
    """One row per feature."""
    counts_a, counts_b = database.count_opinions(phone_a), database.count_opinions(phone_b)
    rows = []
    for feature in features:
        a, b = counts_a.get(feature, (0, 0)), counts_b.get(feature, (0, 0))
        rows.append({"Feature": feature,
                     "A positive %": percent(*a), "A opinions": sum(a),
                     "B positive %": percent(*b), "B opinions": sum(b),
                     "Better": winner(a, b)})
    return rows
