"""What the greenhouse says: its pots, what's in hand, harvests and the gardener (no toolkit)."""

from __future__ import annotations

from greenhouse.crops import Crop
from greenhouse.greenhouse import Greenhouse
from greenhouse.levels import Progress
from greenhouse.pot import Pot

NEEDS = {
    "water": "water",
    "nitrogen": "nitrogen (N feed)",
    "phosphorus": "phosphorus (P feed)",
    "potassium": "potassium (K feed)",
    "weeds": "weeding",
    "bugs": "bug spray",
}
HINT = "Pick something up from the Supplies bench, then click a pot to use it."
TAP_HINT = "Nothing in hand: tap a supply below to pick it up."
CONTROLS = (
    "Click a supply to pick it up, then click pots to use it  ·  with empty hands, click a pot"
    " to look at it or harvest it  ·  right-click puts down"
)
"""How to tend it with a mouse, in a line (under the desktop's greenhouse)."""
TAP_CONTROLS = (
    "Tap a supply below to pick it up; tap it again to put it down.",
    "With a supply in hand, tap pots to use it on them, one after another.",
    "With empty hands, tap a pot to look at it, or to harvest it once it's ripe.",
    "The greenhouse grows in real time, even while you're away. Plants never die: neglected"
    " ones just stop growing.",
)
"""How to tend it on a touch screen, a line each (the help pop-up)."""
GARDENER_HELP = (
    "Each harvest teaches the gardener: the longer a crop takes, the more. Levels open more"
    " stands and new seeds."
)
"""How the gardener grows, on its own (an app that gives its own level says its own)."""


def stand_name(index: int) -> str:
    """Return a stand's name (counted from 1, left to right)."""
    return f"Stand {index + 1}"


def pot_title(pot: Pot) -> str:
    """Return what's in a pot, in a word or two."""
    if pot.crop is not None:
        return pot.crop.label
    return "Soil, nothing planted" if pot.soil else "Empty pot"


def pot_status(pot: Pot, *, touch: bool = False) -> str:
    """Return how a pot's plant is doing, in a line (said for a ``touch`` screen, or a mouse)."""
    if pot.crop is None:
        return "Plant some seeds here." if pot.soil else "Plant seeds: fresh soil comes with them."
    if pot.ripe:
        return f"Ripe! {'Tap' if touch else 'Click'} it with empty hands to harvest."
    state = "growing" if pot.speed() > 0 else "not growing"
    return f"{pot.growth:.0%} grown, {state}. Health {pot.health():.0%}."


def locked_text(level: int) -> str:
    """Return what's said of a stand that isn't open yet."""
    return f"Opens at level {level}"


def needs_text(pot: Pot) -> str:
    """Return what a pot needs, in a line ("" if nothing)."""
    if not pot.soil:
        return ""
    needs = [NEEDS[name] for name in pot.needs()]
    if pot.crop is None:
        needs = [need for need in needs if need == "weeding"]
    return f"Needs {', '.join(needs)}." if needs else "Needs nothing right now."


def harvested_text(greenhouse: Greenhouse) -> str:
    """Return what's been harvested so far (only the crops that have been)."""
    total = greenhouse.total_harvested
    if not total:
        return "Nothing harvested yet"
    parts = [
        f"{count} {crop.label.lower()}" for crop, count in greenhouse.harvested.items() if count
    ]
    return f"{total} harvested ({', '.join(parts)})"


def note(greenhouse: Greenhouse) -> str:
    """Return the greenhouse in a few words (for a card or a title)."""
    if not greenhouse.total_harvested and not greenhouse.growing:
        return "Nothing planted yet"
    return f"{greenhouse.total_harvested:,} harvested  ·  {greenhouse.growing} growing"


def holding_text(label: str, *, touch: bool = False) -> str:
    """Return what's said about what's in hand (with a mouse, or on a ``touch`` screen)."""
    if touch:
        return f"Holding: {label}. Tap pots to use it; tap it again to put it down."
    return f"Holding: {label}. Click pots to use it; right-click to put it down."


def harvest_text(crop: Crop) -> str:
    """Return what's said on harvesting ``crop``."""
    return f"Harvested a {crop.label.lower()}, and two of its seeds."


def gardener_text(progress: Progress) -> str:
    """Return the gardener's level and how far into the next, such as ``Gardener 2 · 5/40 XP``."""
    if progress.top:
        return f"Gardener {progress.level} · everything's open"
    into, needed = progress.into
    return f"Gardener {progress.level} · {into}/{needed} XP"
