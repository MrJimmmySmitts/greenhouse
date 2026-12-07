"""Tests for the desktop (Qt, offscreen): the panel on a stand-in host, and the window."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no windows pop up

try:
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:  # the desktop is optional
    QApplication = None  # type: ignore[assignment,misc]

from greenhouse.crops import Crop
from greenhouse.drawing.layout import WIDE, Rect
from greenhouse.greenhouse import HARVEST, PLANT, Act, Greenhouse
from greenhouse.palette import DARK, LIGHT
from greenhouse.pot import Pot
from greenhouse.save import NAME, read


class StandIn:
    """A host that hands out a greenhouse, notes what's tended, and says yes (or no)."""

    def __init__(self) -> None:
        self.colours = DARK
        self.greenhouse = Greenhouse()
        self.acts: list[Act] = []
        self.said: list[str] = []
        self.agree = True

    def state(self) -> Greenhouse | None:
        return self.greenhouse

    def level(self) -> int:
        return 1

    def tend(self, act: Act) -> bool:
        self.acts.append(act)
        return self.agree

    def say(self, message: str) -> None:
        self.said.append(message)


def ripe(crop: Crop) -> Pot:
    pot = Pot()
    pot.fill(0.0, 5.0)
    pot.plant(crop, 0.0, 5.0)
    pot.growth = 1.0
    return pot


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class PanelTests(unittest.TestCase):
    def setUp(self) -> None:
        from greenhouse.desktop.panel import GreenhousePanel

        self.app = QApplication.instance() or QApplication([])
        self.host = StandIn()
        self.panel = GreenhousePanel(self.host)
        self.addCleanup(self.panel.close)

    def test_it_looks_while_open(self) -> None:
        self.panel.opened()
        self.assertTrue(self.panel.looking)
        self.assertIs(self.panel.view.greenhouse, self.host.greenhouse)
        self.panel.closing()
        self.assertFalse(self.panel.looking)

    def test_a_supply_in_hand_is_used_on_each_pot_clicked(self) -> None:
        self.panel.refresh()
        self.panel.pick_up("lettuce")
        self.panel.use_on(0, alt=False)
        self.panel.use_on(1, alt=False)
        self.assertEqual([(a.action, a.station) for a in self.host.acts], [(PLANT, 0), (PLANT, 1)])
        self.panel.pick_up("lettuce")
        self.assertIsNone(self.panel.view.held, "picked up again: put down")
        self.panel.pick_up("water")
        self.panel.use_on(2, alt=True)
        self.assertIsNone(self.panel.view.held, "a right-click puts it down")
        self.assertEqual(len(self.host.acts), 2)

    def test_empty_hands_harvest_a_ripe_pot(self) -> None:
        self.host.greenhouse.pots[0] = ripe(Crop.TOMATO)
        self.panel.refresh()
        self.panel.use_on(1, alt=False)
        self.assertEqual(self.host.acts, [], "an empty pot is only looked at")
        self.assertEqual(self.panel.view.selected, 1)
        self.panel.use_on(0, alt=False)
        self.assertEqual(self.host.acts, [Act(HARVEST, 0)])
        self.assertEqual(self.host.said, ["Harvested a tomato, and two of its seeds."])
        self.host.agree = False
        self.panel.use_on(0, alt=False)
        self.assertEqual(len(self.host.said), 1, "refused: the host says why, not the panel")

    def test_clicks_on_the_view(self) -> None:
        view = self.panel.view
        self.panel.resize(1000, 800)
        self.panel.refresh()
        tools: list[str] = []
        stands: list[tuple[int, bool]] = []
        downs: list[bool] = []
        view.tool_clicked.connect(tools.append)
        view.stand_clicked.connect(lambda index, alt: stands.append((index, alt)))
        view.put_down.connect(lambda: downs.append(True))

        def click(place: Rect, button: Qt.MouseButton = Qt.MouseButton.LeftButton) -> None:
            x, y = view.fit().to_screen(place.left + place.width / 2, place.top + place.height / 2)
            QTest.mouseClick(view, button, pos=QPoint(round(x), round(y)))

        click(WIDE.slots[0])
        click(WIDE.stands[2])
        click(WIDE.stands[3], Qt.MouseButton.RightButton)
        click(Rect(0, 0, 0, 0), Qt.MouseButton.RightButton)
        view.repaint()
        self.assertEqual(tools, ["lettuce"])
        self.assertEqual(stands, [(2, False), (3, True)])
        self.assertEqual(downs, [True])


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class WindowTests(unittest.TestCase):
    def setUp(self) -> None:
        from greenhouse.desktop.window import GreenhouseWindow

        self.app = QApplication.instance() or QApplication([])
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / NAME
        self.window = GreenhouseWindow(self.path)
        self.addCleanup(self.window.close)
        self.window.show()
        self.app.processEvents()

    def test_it_opens_with_the_gardener(self) -> None:
        self.assertEqual(self.window.windowTitle(), "Greenhouse")
        self.assertEqual(self.window.gardener.text(), "Gardener 1 · 0/20 XP")
        self.assertTrue(self.window.panel.looking)
        self.assertIs(self.window.keeper.colours, DARK)

    def test_planting_is_kept_and_a_refusal_said(self) -> None:
        panel = self.window.panel
        panel.pick_up("lettuce")
        panel.use_on(0, alt=False)
        self.assertEqual([r.action for r in read(self.path).records], [PLANT])
        panel.pick_up("pumpkin")
        panel.use_on(1, alt=False)
        self.assertIn("level 6", self.window.statusBar().currentMessage())

    def test_the_theme_swaps(self) -> None:
        self.window.toggle_theme()
        self.assertIs(self.window.keeper.colours, LIGHT)
        self.assertEqual(self.window.theme.text(), "Dark")
        self.window.theme.click()
        self.assertIs(self.window.keeper.colours, DARK)

    def test_esc_closes_it_and_it_stops_looking(self) -> None:
        QTest.keyClick(self.window, Qt.Key.Key_A)
        self.assertTrue(self.window.isVisible())
        QTest.keyClick(self.window, Qt.Key.Key_Escape)
        self.assertFalse(self.window.isVisible())
        self.assertFalse(self.window.panel.looking)


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class AppTests(unittest.TestCase):
    def test_the_options(self) -> None:
        from greenhouse.desktop.main import options

        self.assertTrue(options(["--light"]).light)
        self.assertFalse(options([]).light)


if __name__ == "__main__":
    unittest.main()
