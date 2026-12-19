"""The Greenhouse inside another app (Number Go Up): all it takes, in one place (no toolkit).

The rules and their words, without the standalone save or its keeper
(:mod:`greenhouse.save`, :mod:`greenhouse.keeper`) and without the apps
(:mod:`greenhouse.desktop`, :mod:`greenhouse.phone`): the host app keeps the
greenhouse's records itself and gives its own gardener's level.

- :class:`Greenhouse` (worked out from the records) and :class:`Act` (one thing done
  to a pot), with the acts the host writes: :data:`PLANT`, :data:`WATER` and
  :data:`HARVEST`; :data:`START_SEEDS`, the seeds a new greenhouse has.
- :class:`Tracker` (the greenhouse kept up to date as records come in) and
  :class:`Crop` (what grows).
- :func:`why_locked` (why the gardener can't do something yet).
- :func:`note` (what to say of a greenhouse), :data:`CONTROLS` and
  :data:`TAP_CONTROLS` (the help, with a mouse and by touch).

The panel and the screen are each toolkit's:
:class:`greenhouse.desktop.panel.GreenhousePanel` (Qt) and
:class:`greenhouse.phone.screen.GreenhouseScreen` (Flet). ``tests/test_embed.py``
checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from greenhouse.crops import Crop
from greenhouse.greenhouse import HARVEST, PLANT, START_SEEDS, WATER, Act, Greenhouse
from greenhouse.levels import why_locked
from greenhouse.tracker import Tracker
from greenhouse.words import CONTROLS, TAP_CONTROLS, note

__all__ = [
    "CONTROLS",
    "HARVEST",
    "PLANT",
    "START_SEEDS",
    "TAP_CONTROLS",
    "WATER",
    "Act",
    "Crop",
    "Greenhouse",
    "Tracker",
    "note",
    "why_locked",
]
