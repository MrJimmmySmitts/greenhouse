"""Tests for the phone's screen (Flet), on a stand-in page: nothing here needs a phone."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

try:
    import flet as ft
except ImportError:  # the phone's screen is optional on the desktop
    ft = None  # type: ignore[assignment]

from greenhouse.crops import Crop
from greenhouse.drawing.layout import TALL, tool_for
from greenhouse.greenhouse import PLANT
from greenhouse.palette import DARK, LIGHT
from greenhouse.pot import Pot
from greenhouse.save import NAME, read


def stand_in(light: bool = False) -> mock.MagicMock:
    page = mock.MagicMock()
    page.platform_brightness = ft.Brightness.LIGHT if light else ft.Brightness.DARK
    return page


@unittest.skipIf(ft is None, "Flet isn't installed")
class PhoneTests(unittest.TestCase):
    def setUp(self) -> None:
        from greenhouse.phone.app import build

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.path = Path(folder.name) / NAME
        self.page = stand_in()
        self.screen = build(self.page, self.path)

    def said(self) -> str:
        snack = self.page.show_dialog.call_args.args[0]
        self.assertIsInstance(snack, ft.SnackBar)
        return str(snack.content.value)

    def test_it_fills_the_page_and_starts_looking(self) -> None:
        self.page.add.assert_called_once()
        self.page.run_task.assert_called_once()
        self.assertEqual(self.page.title, "Greenhouse")
        self.assertEqual(self.page.bgcolor, DARK.bg)
        self.assertTrue(self.screen.looking)
        self.assertEqual(len(self.screen.bench.controls), 4, "13 supplies, four to a row")

    def test_a_supply_in_hand_plants_and_the_gardener_shows(self) -> None:
        lettuce = tool_for("lettuce")
        assert lettuce is not None
        self.screen.pick_up(lettuce)
        self.assertIs(self.screen.held, lettuce)
        self.screen.use_on(0)
        self.assertEqual([r.action for r in read(self.path).records], [PLANT])
        self.assertEqual(self.screen.selected, 0)
        words = [c.value for c in self.screen.info.controls if isinstance(c, ft.Text)]
        self.assertIn("Stand 1: Lettuce", words)
        self.screen.pick_up(lettuce)
        self.assertIsNone(self.screen.held, "tapped again: put down")
        host = self.screen.host
        self.assertEqual(getattr(host, "gardener").value, "Gardener 1 · 0/20 XP")  # noqa: B009 - the phone's own host

    def test_a_refusal_is_said(self) -> None:
        pumpkin = tool_for("pumpkin")
        assert pumpkin is not None
        self.screen.pick_up(pumpkin)
        self.screen.use_on(1)
        self.assertIn("level 6", self.said())

    def test_empty_hands_harvest_a_ripe_pot(self) -> None:
        greenhouse = self.screen.greenhouse
        assert greenhouse is not None
        pot = Pot()
        pot.fill(0.0, 5.0)
        pot.plant(Crop.CARROT, 0.0, 5.0)
        pot.growth = 1.0
        greenhouse.pots[2] = pot
        with mock.patch.object(self.screen.host, "tend", return_value=True) as tend:
            self.screen.use_on(2)
        tend.assert_called_once()
        self.assertEqual(self.said(), "Harvested a carrot, and two of its seeds.")

    def test_a_tap_on_a_stand_and_a_new_width(self) -> None:
        place = TALL.stands[1]
        scale = self.screen.width / TALL.width
        at = ft.Offset((place.left + 1) * scale, (place.top + 1) * scale)
        self.screen._tapped(SimpleNamespace(local_position=at))  # type: ignore[arg-type]
        self.assertEqual(self.screen.selected, 1)
        self.screen._tapped(SimpleNamespace(local_position=ft.Offset(0, 0)))  # type: ignore[arg-type]
        self.screen._tapped(SimpleNamespace(local_position=None))  # type: ignore[arg-type]
        self.assertEqual(self.screen.selected, 1, "a tap between stands does nothing")
        self.screen._resized(SimpleNamespace(width=500.0))  # type: ignore[arg-type]
        self.assertEqual(self.screen.width, 500.0)
        height = self.screen.canvas.height
        assert height is not None
        self.assertAlmostEqual(float(height), 500.0 / TALL.width * TALL.height)

    def test_how_to_play(self) -> None:
        from greenhouse.phone.screen import show_help

        dialog = show_help(self.page, "How to play", ("one", "two"))
        self.page.show_dialog.assert_called_with(dialog)
        ok = dialog.actions[0]
        assert isinstance(ok, ft.TextButton) and ok.on_click is not None
        ok.on_click(None)  # type: ignore[arg-type,call-arg]
        self.page.pop_dialog.assert_called_once()

    def test_it_stops_in_the_background_and_looks_again_after(self) -> None:
        lifecycle = self.page.on_app_lifecycle_state_change
        lifecycle(SimpleNamespace(state=ft.AppLifecycleState.PAUSE))
        self.assertFalse(self.screen.looking)
        lifecycle(SimpleNamespace(state=ft.AppLifecycleState.RESUME))
        self.assertTrue(self.screen.looking)
        self.assertEqual(self.page.run_task.call_count, 2)

    def test_a_light_phone_gets_the_light_theme(self) -> None:
        from greenhouse.phone.app import main

        page = stand_in(light=True)
        with mock.patch.dict("os.environ", {"GREENHOUSE_HOME": self.folder}):
            main(page)
        self.assertEqual(page.bgcolor, LIGHT.bg)


if __name__ == "__main__":
    unittest.main()
