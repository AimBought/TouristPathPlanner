"""Błąd domenowy i wspólna walidacja pól modeli."""
from datetime import date


class DomainError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def check(condition, message):
    if not condition:
        raise DomainError(message)


def string(value, name):
    check(isinstance(value, str) and bool(value.strip()), f"{name}: wymagany niepusty tekst")


def iso_date(value):
    try:
        check(isinstance(value, str) and date.fromisoformat(value).isoformat() == value,
              "Wymagany format daty YYYY-MM-DD")
    except ValueError:
        raise DomainError("Nieprawidłowa data")


def period(start, end):
    for value in (start, end):
        if value is not None:
            iso_date(value)
    check(start is None or end is None or start <= end, "Koniec okresu jest przed początkiem")
