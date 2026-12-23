"""Small helper functions used by many other modules."""

from datetime import datetime

from modules.config import CURRENCY


def now_text():
    """The current date and time as text, e.g. 2026-12-08 14:30."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def clean_text(text):
    """Remove spaces from both ends of what the user typed."""
    return text.strip()


def round_money(amount):
    """Round to 2 decimals so prices never show floating-point noise."""
    return round(amount, 2)


def number_text(amount):
    """1234.5 -> '1,234.50'."""
    return f"{amount:,.2f}"


def format_money(amount):
    """1234.5 -> 'Rs. 1,234.50'."""
    return CURRENCY + " " + number_text(amount)


def money_whole(amount):
    """1234.5 -> 'Rs. 1,235' (no decimals; used on the big dashboard cards)."""
    return CURRENCY + " " + f"{round(amount):,}"


def money_label(label):
    """'Total' -> 'Total (Rs.)'. Table columns ending like this show as money."""
    return label + " (" + CURRENCY + ")"


def make_id(prefix, number, width=3):
    """make_id('P', 7) -> 'P007'.  make_id('INV-', 12, 4) -> 'INV-0012'."""
    digits = str(number)
    return prefix + "0" * (width - len(digits)) + digits


def combine_messages(messages):
    """Join a list of sentences into one message."""
    combined = ""
    for message in messages:
        if combined != "":
            combined = combined + " "
        combined = combined + message
    return combined


def pad_right(text, width):
    """Cut or pad text with spaces so it is exactly `width` characters."""
    text = text[:width]
    return text + " " * (width - len(text))


def pad_left(text, width):
    """Pad with spaces on the left (right-aligns text)."""
    if len(text) >= width:
        return text
    return " " * (width - len(text)) + text


def center_text(text, width):
    """Centre text inside `width` characters."""
    if len(text) >= width:
        return text
    return " " * ((width - len(text)) // 2) + text


def ranked_items(totals, how_many, highest_first=True):
    """Return the top `how_many` (key, value) pairs of a dictionary.

    Uses the technique from the course notes: repeatedly find the best
    item in a COPY, move it to the ranking, and remove it from the copy.
    """
    remaining = totals.copy()
    ranking = []
    while len(ranking) < how_many and len(remaining) > 0:
        best_key = None
        best_value = 0
        for key, value in remaining.items():
            if best_key is None:
                best_key = key
                best_value = value
            elif highest_first and value > best_value:
                best_key = key
                best_value = value
            elif (not highest_first) and value < best_value:
                best_key = key
                best_value = value
        ranking.append((best_key, best_value))
        remaining.pop(best_key)
    return ranking
