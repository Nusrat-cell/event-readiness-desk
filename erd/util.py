from datetime import date, timedelta


def d(text):
    return date.fromisoformat(text)


def working_days_before(day, n):
    """Date that is n working days before `day` (Mon to Fri)."""
    while n > 0:
        day -= timedelta(days=1)
        if day.weekday() < 5:
            n -= 1
    return day
