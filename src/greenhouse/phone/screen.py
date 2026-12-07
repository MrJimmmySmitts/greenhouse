"""The greenhouse on a phone: what's picked out, the stands, and the Supplies bench (Flet).

The stands are the desktop's drawing (:mod:`greenhouse.drawing.draw`) in the
upright layout, :data:`~greenhouse.drawing.layout.TALL`, two to a row,
scrolling. Above them, the picked-out stand and what's in hand are said in words
that wrap; below, fixed, the bench is a grid of buttons. Tap a supply to pick it
up (tap it again to put it down), then tap pots to use it. With empty hands, a
tap looks at a pot, or harvests it once it's ripe. The greenhouse grows in real
time, so the screen looks again every second while it's up.

Its host (:class:`PhoneHost`) is a :class:`~greenhouse.host.GreenhouseHost` that
also gives the Flet page, and anything to put beside the title.
"""

from __future__ import annotations

import asyncio
import contextlib
from typing import Any, Protocol

import flet as ft
import flet.canvas as cv
from sketchkit.fit import Fit
from sketchkit.flet.canvas import CanvasSketch
from sketchkit.flet.shapes import ShapeCache

from greenhouse.drawing.draw import draw, tool_words
from greenhouse.drawing.layout import TALL, TOOLS, Tool
from greenhouse.greenhouse import HARVEST, Act, Greenhouse
from greenhouse.host import GreenhouseHost
from greenhouse.words import (
    TAP_CONTROLS,
    TAP_HINT,
    harvest_text,
    harvested_text,
    holding_text,
    needs_text,
    pot_status,
    pot_title,
    stand_name,
)

LOOK = 1.0  # seconds between looks at the greenhouse
ACROSS = 4  # supplies to a row on the bench
START_WIDTH = 360.0  # the stands' width until the screen says (pixels)


class PhoneHost(GreenhouseHost, Protocol):
    """Whoever shows the greenhouse on a phone: a host with the Flet page."""

    @property
    def page(self) -> ft.Page:
        """The Flet page."""
        ...

    def extras(self) -> list[ft.Control]:
        """Return anything to show beside the title (the gardener's level, say)."""
        ...


def show_help(page: ft.Page, title: str, lines: tuple[str, ...]) -> ft.AlertDialog:
    """Pop up how to play, a line each, until OK is tapped; return the pop-up."""
    dialog = ft.AlertDialog(
        title=ft.Text(title),
        content=ft.Column([ft.Text(line, size=14) for line in lines], tight=True, spacing=10),
        actions=[ft.TextButton("OK", on_click=lambda _e: page.pop_dialog())],
    )
    page.show_dialog(dialog)
    return dialog


class GreenhouseScreen:
    """The greenhouse, full screen; :meth:`start` keeps it looking, :meth:`stop` stops.

    ``title`` heads it, and ``help`` is how to tend it, a line each (the
    greenhouse's own by default: an app with its own level says its own).
    """

    def __init__(self, host: PhoneHost, title: str, help: tuple[str, ...] = TAP_CONTROLS) -> None:
        """Build the screen and look at the greenhouse."""
        self.host = host
        self.greenhouse: Greenhouse | None = None
        self.level = 1
        self.selected: int | None = None
        self.held: Tool | None = None
        self._running = False
        colours = host.colours
        heading = ft.Text(title, size=20, weight=ft.FontWeight.W_700)
        top = ft.Row([heading, *host.extras()], vertical_alignment=ft.CrossAxisAlignment.END)
        self.info = ft.Column(spacing=2)
        self.width = START_WIDTH
        self.canvas = cv.Canvas(height=self._height(), on_resize=self._resized)
        self._shapes = ShapeCache()
        self.stands = ft.GestureDetector(content=self.canvas, on_tap_up=self._tapped)
        self.bench = ft.Column(spacing=6)
        how = ft.IconButton(
            ft.Icons.HELP_OUTLINE,
            tooltip="How to play",
            on_click=lambda _e: show_help(host.page, f"How to play {title}", help),
        )
        supplies = ft.Text("Supplies", size=12, weight=ft.FontWeight.W_600, color=colours.muted)
        self.control = ft.Column(
            [
                top,
                self.info,
                ft.Column(
                    [self.stands],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                ft.Row([supplies, how], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                self.bench,
            ],
            expand=True,
            spacing=8,
        )
        self.refresh()

    # ----- looking -----

    def start(self) -> None:
        """Look at the greenhouse every second while the screen is up."""
        if not self._running:
            self._running = True
            self.host.page.run_task(self._run)

    @property
    def looking(self) -> bool:
        """Return whether it's looking at the greenhouse every second (while it's up)."""
        return self._running

    def stop(self) -> None:
        """Stop looking (the screen is going, or the app went to the background)."""
        self._running = False

    async def _run(self) -> None:
        while self._running:
            await asyncio.sleep(LOOK)
            if self._running:
                self.refresh()

    def refresh(self) -> None:
        """Look at the greenhouse and show it as it is now."""
        greenhouse = self.host.state()
        if greenhouse is not None:
            self.greenhouse = greenhouse
            self.level = self.host.level()
        self.redraw()

    def redraw(self) -> None:
        """Show the words, the stands and the bench."""
        greenhouse = self.greenhouse
        if greenhouse is None:
            return
        self.info.controls = self._words(greenhouse)
        fit = Fit.of(TALL.width, TALL.height, self.width, self._height(), 0.0)
        sketch = CanvasSketch(fit, self.host.colours)
        draw(sketch, greenhouse, TALL, selected=self.selected, held=self.held, level=self.level)
        shapes = self._shapes.shapes(sketch.marks)
        if shapes is not None:
            self.canvas.shapes = shapes
        self.canvas.height = self._height()
        self.bench.controls = self._bench(greenhouse)
        with contextlib.suppress(RuntimeError):  # not on the page yet (it draws once it is)
            self.control.update()

    # ----- tending -----

    def pick_up(self, tool: Tool) -> None:
        """Pick up ``tool`` (or put it down if it's already in hand)."""
        holding = self.held is not None and self.held.key == tool.key
        self.held = None if holding else tool
        self.redraw()

    def use_on(self, index: int) -> None:
        """Use what's in hand on stand ``index``; with empty hands, look at it or harvest it."""
        self.selected = index
        greenhouse = self.greenhouse
        if self.held is not None:
            self.host.tend(self.held.act(index))  # (a refusal is said by the host)
        elif greenhouse is not None and greenhouse.pots[index].ripe:
            crop = greenhouse.pots[index].crop
            if self.host.tend(Act(HARVEST, index)) and crop is not None:
                self.host.say(harvest_text(crop))
        self.refresh()

    # ----- parts -----

    def _height(self) -> float:
        return self.width / TALL.width * TALL.height

    def _resized(self, event: cv.CanvasResizeEvent) -> None:
        width = float(event.width)
        if width > 0 and abs(width - self.width) > 0.5:
            self.width = width
            self.redraw()

    def _tapped(self, event: ft.TapEvent[Any]) -> None:
        position = event.local_position
        if position is None:
            return
        fit = Fit.of(TALL.width, TALL.height, self.width, self._height(), 0.0)
        spot = fit.to_game(position.x, position.y)
        index = TALL.stand_at(spot.x, spot.y)
        if index is not None:
            self.use_on(index)

    def _words(self, greenhouse: Greenhouse) -> list[ft.Control]:
        colours = self.host.colours
        lines: list[ft.Control] = []
        if self.selected is not None:
            pot = greenhouse.pots[self.selected]
            heading = f"{stand_name(self.selected)}: {pot_title(pot)}"
            lines.append(ft.Text(heading, size=14, weight=ft.FontWeight.W_700))
            lines.append(ft.Text(pot_status(pot, touch=True), size=13))
            needs = needs_text(pot)
            if needs:
                lines.append(ft.Text(needs, size=12, color=colours.muted))
        if self.held is not None:
            words = holding_text(self.held.label, touch=True)
            lines.append(ft.Text(words, size=12, color=colours.primary))
        else:
            lines.append(ft.Text(TAP_HINT, size=12, color=colours.muted))
        lines.append(ft.Text(harvested_text(greenhouse), size=12, color=colours.muted))
        return lines

    def _bench(self, greenhouse: Greenhouse) -> list[ft.Control]:
        buttons = [self._supply(tool, greenhouse) for tool in TOOLS]
        return [
            ft.Row(buttons[start : start + ACROSS], spacing=6)
            for start in range(0, len(buttons), ACROSS)
        ]

    def _supply(self, tool: Tool, greenhouse: Greenhouse) -> ft.Control:
        words = "\n".join(tool_words(tool, greenhouse, self.level))
        holding = self.held is not None and self.held.key == tool.key
        kind = ft.FilledButton if holding else ft.OutlinedButton
        return kind(
            content=ft.Text(words, size=12, text_align=ft.TextAlign.CENTER),
            expand=True,
            on_click=lambda _e, chosen=tool: self.pick_up(chosen),
        )
