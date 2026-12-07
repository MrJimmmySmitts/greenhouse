"""Keeping the greenhouse up to date without working it out from the start each time.

The greenhouse is worked out from its records (:func:`greenhouse.greenhouse.build`).
Doing that from the start each time would get slower as it gets older, so a
:class:`Tracker` keeps the last one and moves it on: by the time passed, and by
any new records that come after it. Only a record from before it (one synced in
from another device) means working it out again from the start. A pot that's
settled is skipped ahead, so a year away costs about a millisecond.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from greenhouse.greenhouse import Act, Greenhouse, build, hours
from greenhouse.record import Logged


class Tracker:
    """The greenhouse as of the records it's been given; each record known by its order."""

    def __init__(self) -> None:
        """Start knowing nothing (the first look works it out from the start)."""
        self._greenhouse: Greenhouse | None = None
        self._known: set[tuple[datetime, str]] = set()
        self.rebuilds = 0  # how many times it was worked out from the start (for tests)

    def state(self, records: Iterable[Logged], now: datetime) -> Greenhouse:
        """Return the greenhouse at ``now``, from every one of its ``records``."""
        records = list(records)
        new = sorted((r for r in records if r.order not in self._known), key=lambda r: r.order)
        greenhouse = self._greenhouse
        if greenhouse is None or any(hours(record.at) < greenhouse.clock for record in new):
            greenhouse = self._rebuild(records, now)
        else:
            self._play(greenhouse, new)
        greenhouse.wait(hours(now))
        return greenhouse

    def _rebuild(self, records: list[Logged], now: datetime) -> Greenhouse:
        self.rebuilds += 1
        self._greenhouse = build(records, now)
        self._known = {record.order for record in records}
        return self._greenhouse

    def _play(self, greenhouse: Greenhouse, records: list[Logged]) -> None:
        for record in records:
            act = Act.of(record)
            self._known.add(record.order)
            if act is not None:
                greenhouse.wait(hours(record.at))
                greenhouse.apply(act, record)
