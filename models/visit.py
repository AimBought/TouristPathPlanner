from dataclasses import dataclass

from .validation import check, string


@dataclass(frozen=True)
class VisitProduct:
    """Sposób zwiedzania jednej atrakcji. Wiele miejsc łączymy przez Offer."""
    name: str
    description: str
    attraction_id: str
    mode: str
    duration_minutes: int
    admission_included: bool
    language: str = "pl"
    meeting_point: str = "Do ustalenia"

    def __post_init__(self):
        for key in ("name", "description", "attraction_id", "language", "meeting_point"):
            string(getattr(self, key), key)
        check(self.mode in {"guided", "self_guided", "audio", "exterior"}, "Nieznany mode zwiedzania")
        check(type(self.duration_minutes) is int and self.duration_minutes > 0, "Czas musi być dodatnią liczbą minut")
        check(type(self.admission_included) is bool, "admission_included wymaga true lub false")
        check(self.mode != "exterior" or not self.admission_included,
              "Oglądanie z zewnątrz nie może oznaczać wstępu do wnętrza")
