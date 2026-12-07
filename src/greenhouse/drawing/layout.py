"""Where everything sits in the greenhouse, in its own units (no toolkit).

There are two layouts. :data:`WIDE`, for the computer, is the user's wireframe:
seven stands in an arc (from the left, round over the top, to the right) and a
wide Supplies bench along the bottom middle (the seeds above, the rest below),
with the space inside the arc saying what's selected and what's in hand.
:data:`TALL`, for an upright phone, has just the stands, two to a row (the last
in the middle): the phone shows the bench as buttons below them, and what's
selected as words above, where they can wrap.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from greenhouse.crops import Crop, Nutrient
from greenhouse.greenhouse import FEED, PLANT, SOIL, SPRAY, STATIONS, WATER, WEED, Act

STAND = (4.6, 6.0)  # each stand's width and height
# The wide layout:
WIDTH = 34.0
HEIGHT = 26.0
ARC_CENTRE = (17.0, 18.0)
ARC_REACH = (13.0, 12.5)  # across and up
BENCH = (7.0, 20.2, 20.0, 5.4)  # left, top, width, height
SLOT_GAP = 0.2
SLOT_TOP = 1.0  # below the bench's top, under its name
INFO = (17.0, 12.0)  # the top middle of the space inside the arc
# The tall layout:
GAP = 0.4  # round and between its stands
ACROSS = 2  # stands to a row


@dataclass(frozen=True)
class Rect:
    """A rectangle: left, top, width, height."""

    left: float
    top: float
    width: float
    height: float

    def holds(self, x: float, y: float) -> bool:
        """Return whether (``x``, ``y``) is inside it."""
        return self.left <= x <= self.left + self.width and self.top <= y <= self.top + self.height


@dataclass(frozen=True)
class Tool:
    """Something on the Supplies bench: what it's called, and what it does to a pot."""

    key: str
    label: str
    action: str
    crop: Crop | None = None
    nutrient: Nutrient | None = None

    def act(self, station: int) -> Act:
        """Return using it on ``station``."""
        return Act(self.action, station, self.crop, self.nutrient)


TOOLS: tuple[Tool, ...] = (
    *(Tool(crop.key, f"{crop.label} seeds", PLANT, crop=crop) for crop in Crop),
    Tool("soil", "Fresh soil", SOIL),
    Tool("water", "Water", WATER),
    *(Tool(n.key, f"{n.letter} feed", FEED, nutrient=n) for n in Nutrient),
    Tool("weed", "Pull weeds", WEED),
    Tool("spray", "Bug spray", SPRAY),
)


def tool_for(key: str) -> Tool | None:
    """Return the supply called ``key``, if there is one."""
    return next((tool for tool in TOOLS if tool.key == key), None)


@dataclass(frozen=True)
class Layout:
    """Where the stands sit, and the bench and the words if this layout draws them."""

    width: float
    height: float
    stands: tuple[Rect, ...]
    bench: Rect | None = None
    slots: tuple[Rect, ...] = ()  # each supply's place on the bench
    info: tuple[float, float] | None = None  # the top middle of the words, if drawn

    def stand_at(self, x: float, y: float) -> int | None:
        """Return the stand at (``x``, ``y``), if there's one there."""
        return next((i for i, place in enumerate(self.stands) if place.holds(x, y)), None)

    def tool_at(self, x: float, y: float) -> Tool | None:
        """Return the supply at (``x``, ``y``), if there's one there."""
        return next((TOOLS[i] for i, place in enumerate(self.slots) if place.holds(x, y)), None)


def _arc_stand(index: int) -> Rect:
    angle = math.pi * (1 - index / (STATIONS - 1))
    x = ARC_CENTRE[0] + ARC_REACH[0] * math.cos(angle)
    y = ARC_CENTRE[1] - ARC_REACH[1] * math.sin(angle)
    width, height = STAND
    return Rect(x - width / 2, y - height / 2, width, height)


def _bench_rows() -> list[list[int]]:
    """Return which supplies sit on each of the bench's rows: the seeds, then the rest."""
    seeds = [i for i, tool in enumerate(TOOLS) if tool.crop is not None]
    return [seeds, [i for i in range(len(TOOLS)) if i not in seeds]]


def _slots() -> tuple[Rect, ...]:
    left, top, width, height = BENCH
    rows = _bench_rows()
    tall = (height - SLOT_TOP - SLOT_GAP * len(rows)) / len(rows)
    places: dict[int, Rect] = {}
    for row, indices in enumerate(rows):
        each = (width - SLOT_GAP * (len(indices) + 1)) / len(indices)
        y = top + SLOT_TOP + row * (tall + SLOT_GAP)
        for column, index in enumerate(indices):
            places[index] = Rect(left + SLOT_GAP + column * (each + SLOT_GAP), y, each, tall)
    return tuple(places[i] for i in range(len(TOOLS)))


def _wide() -> Layout:
    return Layout(
        WIDTH,
        HEIGHT,
        tuple(_arc_stand(i) for i in range(STATIONS)),
        Rect(*BENCH),
        _slots(),
        INFO,
    )


def _tall() -> Layout:
    width, height = STAND
    across = ACROSS * width + (ACROSS + 1) * GAP
    rows = -(-STATIONS // ACROSS)
    stands = []
    for index in range(STATIONS):
        row, column = divmod(index, ACROSS)
        alone = index == STATIONS - 1 and STATIONS % ACROSS  # the last, on a row of its own
        left = (across - width) / 2 if alone else GAP + column * (width + GAP)
        stands.append(Rect(left, GAP + row * (height + GAP), width, height))
    return Layout(across, GAP + rows * (height + GAP), tuple(stands))


WIDE = _wide()
"""The computer's layout: the user's wireframe, with the bench and the words drawn."""
TALL = _tall()
"""The phone's layout: the stands only, two to a row."""
