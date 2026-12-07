"""The greenhouse's colours: a light and a dark theme, in leaf green (no toolkit).

The :class:`~sketchkit.palette.Palette` they fill in is sketchkit's. An app that
brings the greenhouse into its own draws it in its own theme instead.
"""

from __future__ import annotations

from sketchkit.palette import Palette

LIGHT = Palette(
    name="light",
    bg="#EEF3EE",
    surface="#FFFFFF",
    raised="#FFFFFF",
    field="#F5F8F4",
    track="#E6EDE5",
    border="#D8E2D6",
    shadow="#D6DFD4",
    text="#0F1A12",
    muted="#56665A",
    faint="#97A69A",
    hover="#EEF6EE",
    primary="#15803D",
    primary_hover="#166534",
    on_primary="#FFFFFF",
    primary_soft="#DCF2E3",
    green="#047857",
    amber="#B45309",
    purple="#6D28D9",
    red="#DC2626",
)
DARK = Palette(
    name="dark",
    bg="#0E1410",
    surface="#151D17",
    raised="#1F2A22",
    field="#0F1611",
    track="#0F1611",
    border="#28352B",
    shadow="#070A08",
    text="#E5EFE7",
    muted="#8A9A8D",
    faint="#4D5C50",
    hover="#1B261E",
    primary="#22C55E",
    primary_hover="#4ADE80",
    on_primary="#06210F",
    primary_soft="#123321",
    green="#10B981",
    amber="#F59E0B",
    purple="#8B5CF6",
    red="#EF4444",
)
