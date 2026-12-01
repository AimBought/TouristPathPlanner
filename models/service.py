from dataclasses import dataclass, field

from .common import Closure
from .validation import check, string


@dataclass(frozen=True)
class AdditionalService:
    name: str
    description: str
    service_type: str
    details: dict = field(default_factory=dict)
    closures: list[Closure] = field(default_factory=list)

    def __post_init__(self):
        for key in ("name", "description", "service_type"):
            string(getattr(self, key), key)
        check(isinstance(self.details, dict), "details musi być obiektem JSON")
