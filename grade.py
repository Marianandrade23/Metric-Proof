"""Compare the rows the AI's query returned with the rows of the correct query.

I compare answers, not SQL text, because many different queries are right.
"""

from decimal import Decimal

TOLERANCE = 0.001  # 0.1%, enough for rounding but not for a real mistake


def _is_number(value):
    return isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)


def _close(value, expected, rate):
    if not _is_number(value):
        return False
    # A rate can be written as 0.05 or as 5 (percent). Both are fine.
    options = [float(value), float(value) / 100] if rate else [float(value)]
    return any(abs(v - float(expected)) <= TOLERANCE * abs(float(expected)) for v in options)


def is_correct(rows, expected, rate=False):
    """True if the answer matches. Row order and extra columns don't matter."""
    if len(rows) != len(expected):
        return False
    if len(expected[0]) == 1:  # one single number
        return any(_close(v, expected[0][0], rate) for v in rows[0])
    for label, number in expected:  # one number per group
        matching = [row for row in rows if label in row]
        if len(matching) != 1 or not any(_close(v, number, rate) for v in matching[0]):
            return False
    return True
