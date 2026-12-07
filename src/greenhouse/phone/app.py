"""The greenhouse on a phone, on a page of its own (Flet).

:class:`KeeperOnPhone` is the screen's host: a :class:`~greenhouse.keeper.Keeper`
for the save, on the page, with the gardener's level beside the title. The theme
follows the phone's light or dark mode. It stops looking when the app goes to
the background. Run it with ``flet run`` on ``mobile/src`` (or the APK).
"""

from __future__ import annotations

import contextlib
from pathlib import Path

import flet as ft

from greenhouse.greenhouse import Act
from greenhouse.keeper import Keeper
from greenhouse.palette import DARK, LIGHT
from greenhouse.phone.screen import GreenhouseScreen
from greenhouse.save import NAME, save_dir
from greenhouse.words import GARDENER_HELP, TAP_CONTROLS, gardener_text

TITLE = "🌱 Greenhouse"


class KeeperOnPhone(Keeper):
    """The greenhouse's keeper on a phone's page: the screen's host."""

    def __init__(self, page: ft.Page, path: Path) -> None:
        """Keep the save at ``path`` for the screen on ``page``, in the phone's light or dark."""
        self.page = page
        self.gardener = ft.Text("", size=12)
        light = page.platform_brightness == ft.Brightness.LIGHT
        super().__init__(path, LIGHT if light else DARK, self._snack)

    def _snack(self, message: str) -> None:
        self.page.show_dialog(ft.SnackBar(ft.Text(message)))

    def extras(self) -> list[ft.Control]:
        """Return the gardener's level, for beside the title."""
        self.show_gardener()
        return [self.gardener]

    def show_gardener(self) -> None:
        """Show the gardener's level and experience."""
        self.gardener.value = gardener_text(self.progress)
        with contextlib.suppress(RuntimeError):  # not on the page yet
            self.gardener.update()

    def tend(self, act: Act) -> bool:
        """Do ``act`` (see :meth:`Keeper.tend`), then show the gardener as they are now."""
        done = super().tend(act)
        self.show_gardener()
        return done


def build(page: ft.Page, path: Path | None = None) -> GreenhouseScreen:
    """Put the greenhouse on ``page`` (the save at ``path``, or the phone's), and start it."""
    page.title = "Greenhouse"
    host = KeeperOnPhone(page, path or save_dir() / NAME)
    page.bgcolor = host.colours.bg
    screen = GreenhouseScreen(host, TITLE, (*TAP_CONTROLS, GARDENER_HELP))
    page.add(ft.SafeArea(ft.Container(screen.control, padding=12, expand=True), expand=True))

    def lifecycle(event: ft.AppLifecycleStateChangeEvent) -> None:
        if event.state == ft.AppLifecycleState.RESUME:
            screen.refresh()
            screen.start()
        elif event.state in (ft.AppLifecycleState.PAUSE, ft.AppLifecycleState.HIDE):
            screen.stop()

    page.on_app_lifecycle_state_change = lifecycle
    screen.start()
    return screen


def main(page: ft.Page) -> None:
    """Flet's entry point: the greenhouse, full screen."""
    build(page)
