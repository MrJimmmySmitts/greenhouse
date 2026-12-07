"""The greenhouse on its own: a :class:`Keeper` over its save, the screens' host (no toolkit).

It reads the save once (a damaged one is put aside and said), works the
greenhouse out from the records (:class:`~greenhouse.tracker.Tracker`), and for
each thing done checks it can be (in the greenhouse, and at the gardener's
level), records it and writes the save whole. The gardener's level comes from
what's been harvested (:class:`~greenhouse.levels.Progress`).
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from sketchkit.palette import Palette

from greenhouse.greenhouse import Act, Greenhouse
from greenhouse.levels import Progress, why_locked
from greenhouse.record import Record, utc_now
from greenhouse.save import load, store
from greenhouse.tracker import Tracker


class Keeper:
    """The greenhouse kept at ``path``: what the screens show, and what they do to it."""

    def __init__(
        self,
        path: Path,
        colours: Palette,
        tell: Callable[[str], None],
        now: Callable[[], datetime] = utc_now,
    ) -> None:
        """Open the save at ``path``; ``tell`` shows a message, ``now`` gives the time (UTC)."""
        self.path = path
        self.colours = colours
        self._tell = tell
        self._now = now
        self.save, problem = load(path)
        self._tracker = Tracker()
        if problem:
            tell(problem)

    def say(self, message: str) -> None:
        """Show ``message``."""
        self._tell(message)

    def state(self) -> Greenhouse:
        """Return the greenhouse as it is now."""
        return self._tracker.state(self.save.records, self._now())

    @property
    def progress(self) -> Progress:
        """Return the gardener's progress, from what's been harvested."""
        return Progress.of(self.state())

    def level(self) -> int:
        """Return the gardener's level."""
        return self.progress.level

    def tend(self, act: Act) -> bool:
        """Do ``act`` now, and keep it; if it can't be done, say why and return ``False``."""
        greenhouse = self.state()
        reason = greenhouse.why_not(act) or why_locked(act, self.level(), greenhouse)
        if reason is not None:
            self.say(reason)
            return False
        record = Record(act.action, self._now(), act.data(), uuid.uuid4().hex)
        self.save.records.append(record)
        store(self.path, self.save)
        return True
