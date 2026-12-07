"""What the greenhouse is worked out from: a record of each thing done in it (no toolkit).

The greenhouse is never stored, only what was done in it, one record each:
planting, watering, feeding, weeding, spraying, harvesting, fresh soil. Anything
with an action, a time, its data and an order every device agrees on will do
(:class:`Logged`): on its own, the greenhouse keeps :class:`Record` objects in
its save; an app may hand it its own (Number Go Up's ledger entries).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol


class Logged(Protocol):
    """Something done in the greenhouse, as it was recorded."""

    @property
    def action(self) -> str:
        """What was done (one of :data:`greenhouse.greenhouse.ACTIONS`)."""
        ...

    @property
    def at(self) -> datetime:
        """When (aware, in UTC)."""
        ...

    @property
    def data(self) -> Mapping[str, Any]:
        """Where, and with what: ``station``, and ``crop`` or ``nutrient`` (by key)."""
        ...

    @property
    def order(self) -> tuple[datetime, str]:
        """A sort key every device agrees on (the time, then something unique)."""
        ...


@dataclass(frozen=True)
class Record:
    """One thing done in the greenhouse, as its own save keeps it."""

    action: str
    at: datetime
    data: dict[str, Any] = field(default_factory=dict)
    uid: str = ""

    @property
    def order(self) -> tuple[datetime, str]:
        """Return a sort key that every device agrees on."""
        return self.at, self.uid


def utc_now() -> datetime:
    """Return the time now, in UTC."""
    return datetime.now(UTC)
