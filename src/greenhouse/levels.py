"""The gardener's levels: experience from harvests, and what each level opens (no toolkit).

Each harvest teaches the gardener: a crop gives as much experience as the hours
it takes to ripen (:func:`xp_of`), so a pumpkin teaches three times a lettuce.
Experience is worked out from what's been harvested, so it needs no keeping of
its own. Level ``n`` takes :func:`xp_for` it, each a little further than the
last, up to :data:`TOP`.

Levels open the greenhouse a stand at a time (three to start, all seven at
level 5) and bring new crops (:data:`CROP_LEVELS`). An app may give its own
level instead (Number Go Up gives the character's). What a level opens is
checked only when something new is done (:func:`why_locked`): a stand already in
use stays open, and nothing done before is ever undone.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from greenhouse.crops import Crop
from greenhouse.greenhouse import PLANT, STATIONS, Act, Greenhouse
from greenhouse.pot import Pot

STEP = 20  # level 2 takes 20, level 3 40 more, level 4 60 more, ...
FIRST_STANDS = 3  # open at level 1; each level after opens one more
CROP_LEVELS = {
    Crop.LETTUCE: 1,
    Crop.CARROT: 1,
    Crop.TOMATO: 1,
    Crop.BEAN: 2,
    Crop.PEPPER: 4,
    Crop.PUMPKIN: 6,
}
"""The level each crop's seeds come at."""
TOP = max(*CROP_LEVELS.values(), STATIONS - FIRST_STANDS + 1)
"""The highest level: everything open (more would change nothing)."""


def xp_of(crop: Crop) -> int:
    """Return the experience harvesting ``crop`` gives: the hours it takes to ripen."""
    return round(crop.hours)


def harvest_xp(harvested: Mapping[Crop, int]) -> int:
    """Return the experience all of ``harvested`` has given."""
    return sum(xp_of(crop) * count for crop, count in harvested.items())


def xp_for(level: int) -> int:
    """Return the experience it takes to reach ``level`` (none for level 1 or below)."""
    steps = max(min(level, TOP) - 1, 0)
    return STEP * steps * (steps + 1) // 2


def level_for(xp: int) -> int:
    """Return the level ``xp`` experience reaches."""
    level = 1
    while level < TOP and xp >= xp_for(level + 1):
        level += 1
    return level


def stand_level(station: int) -> int:
    """Return the level stand ``station`` (from 0) opens at."""
    return max(1, station - FIRST_STANDS + 2)


def stands_open(level: int) -> int:
    """Return how many stands are open at ``level`` (the first that many)."""
    return min(STATIONS, FIRST_STANDS + max(level, 1) - 1)


def in_use(pot: Pot) -> bool:
    """Return whether a pot has soil or a plant (its stand stays open, whatever the level)."""
    return pot.soil or pot.crop is not None


def stand_open(greenhouse: Greenhouse, station: int, level: int) -> bool:
    """Return whether stand ``station`` can be used at ``level``."""
    return station < stands_open(level) or in_use(greenhouse.pots[station])


def why_locked(act: Act, level: int, greenhouse: Greenhouse) -> str | None:
    """Return why ``level`` can't do ``act`` yet (``None`` if it can).

    Only for something new: what's played through again is never checked.
    """
    if 0 <= act.station < STATIONS and not stand_open(greenhouse, act.station, level):
        return f"Stand {act.station + 1} opens at gardener level {stand_level(act.station)}."
    if act.action == PLANT and act.crop is not None and CROP_LEVELS[act.crop] > level:
        return f"{act.crop.label} seeds come at gardener level {CROP_LEVELS[act.crop]}."
    return None


@dataclass(frozen=True)
class Progress:
    """Where the gardener is: their experience, level, and how far into the next."""

    xp: int

    @classmethod
    def of(cls, greenhouse: Greenhouse) -> Progress:
        """Return the gardener's progress from what ``greenhouse`` has harvested."""
        return cls(harvest_xp(greenhouse.harvested))

    @property
    def level(self) -> int:
        """Return the level the experience reaches."""
        return level_for(self.xp)

    @property
    def top(self) -> bool:
        """Return whether the gardener is at the highest level."""
        return self.level >= TOP

    @property
    def into(self) -> tuple[int, int]:
        """Return (experience into this level, what the next takes); (0, 0) at the top."""
        if self.top:
            return 0, 0
        start = xp_for(self.level)
        return self.xp - start, xp_for(self.level + 1) - start
