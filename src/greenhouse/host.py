"""What the greenhouse's screens need from whoever shows them: a :class:`GreenhouseHost`.

On its own, the greenhouse's :class:`~greenhouse.keeper.Keeper` is the host,
over its save. An app that brings the greenhouse into its own (Number Go Up)
gives its own: the greenhouse from its records, its own level, and its own
way of saying things. The screens are the desktop's
(:class:`~greenhouse.desktop.panel.GreenhousePanel`) and the phone's
(:class:`~greenhouse.phone.screen.GreenhouseScreen`, whose host also gives the
Flet page).
"""

from __future__ import annotations

from typing import Protocol

from sketchkit.palette import Palette

from greenhouse.greenhouse import Act, Greenhouse


class GreenhouseHost(Protocol):
    """Whoever shows the greenhouse: its state, the gardener's level, tending it, saying."""

    @property
    def colours(self) -> Palette:
        """The theme to draw in."""
        ...

    def state(self) -> Greenhouse | None:
        """Return the greenhouse as it is now (``None`` if it can't be looked at)."""
        ...

    def level(self) -> int:
        """Return the gardener's level (which stands and crops are open)."""
        ...

    def tend(self, act: Act) -> bool:
        """Do ``act`` now; return whether it was done (if not, the host says why)."""
        ...

    def say(self, message: str) -> None:
        """Show ``message`` for a while (a harvest, say)."""
