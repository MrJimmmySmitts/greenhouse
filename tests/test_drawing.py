"""Tests for the greenhouse on screen: where things sit, what's drawn, and what's said."""

from __future__ import annotations

import unittest
from typing import Any

from greenhouse.crops import Crop, Nutrient
from greenhouse.drawing.draw import draw, nutrient_colour, tool_words
from greenhouse.drawing.layout import TALL, TOOLS, WIDE, Layout, tool_for
from greenhouse.greenhouse import STATIONS, Greenhouse
from greenhouse.levels import TOP, Progress, xp_for
from greenhouse.palette import DARK, LIGHT
from greenhouse.pot import Pot
from greenhouse.words import (
    gardener_text,
    harvest_text,
    harvested_text,
    holding_text,
    needs_text,
    note,
    pot_status,
    pot_title,
)


class Recorder:
    """A sketch that notes what it's asked to draw."""

    def __init__(self, colours: Any = LIGHT) -> None:
        self.colours = colours
        self.marks: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        def mark(*args: Any, **kwargs: Any) -> float:
            self.marks.append((name, args, kwargs))
            return 10.0

        return mark

    def named(self, name: str) -> list[tuple[Any, ...]]:
        return [args for kind, args, _ in self.marks if kind == name]

    def words(self) -> list[str]:
        return [args[2] for args in self.named("text")]


def growing(crop: Crop = Crop.LETTUCE, growth: float = 0.5) -> Pot:
    """Return a pot of ``crop``, watered and fed, ``growth`` of the way."""
    pot = Pot()
    pot.fill(0.0, 5.0)
    pot.plant(crop, 0.0, 5.0)
    pot.give_water()
    pot.growth = growth
    return pot


def drawn(greenhouse: Greenhouse, layout: Layout = WIDE, **options: Any) -> Recorder:
    sketch = Recorder()
    draw(sketch, greenhouse, layout, **options)  # type: ignore[arg-type]
    return sketch


class LayoutTests(unittest.TestCase):
    def test_every_stand_is_found_where_it_sits(self) -> None:
        for layout in (WIDE, TALL):
            self.assertEqual(len(layout.stands), STATIONS)
            for index, place in enumerate(layout.stands):
                middle = (place.left + place.width / 2, place.top + place.height / 2)
                self.assertEqual(layout.stand_at(*middle), index)
                self.assertGreaterEqual(place.left, 0)
                self.assertLessEqual(place.left + place.width, layout.width)
                self.assertLessEqual(place.top + place.height, layout.height)
        self.assertIsNone(WIDE.stand_at(-1, -1))

    def test_the_bench_holds_the_seeds_above_the_rest(self) -> None:
        bench = WIDE.bench
        assert bench is not None
        self.assertEqual(len(WIDE.slots), len(TOOLS))
        tops = {spot.top for spot in WIDE.slots}
        self.assertEqual(len(tops), 2, "two rows")
        for tool, spot in zip(TOOLS, WIDE.slots, strict=True):
            self.assertEqual(spot.top == min(tops), tool.crop is not None, tool.key)
            self.assertTrue(bench.holds(spot.left, spot.top))
            self.assertTrue(bench.holds(spot.left + spot.width, spot.top + spot.height))
            middle = (spot.left + spot.width / 2, spot.top + spot.height / 2)
            self.assertEqual(WIDE.tool_at(*middle), tool)
        self.assertIsNone(WIDE.tool_at(0, 0))
        self.assertIsNone(TALL.bench, "the phone's bench is buttons")

    def test_a_supply_by_its_key(self) -> None:
        water = tool_for("water")
        assert water is not None
        self.assertEqual(water.act(3).station, 3)
        self.assertIsNone(tool_for("hose"))


class DrawingTests(unittest.TestCase):
    def test_a_new_greenhouse_at_the_first_level(self) -> None:
        sketch = drawn(Greenhouse(), level=1)
        words = sketch.words()
        self.assertEqual(words.count("Empty pot"), 3)
        for opens in (2, 3, 4, 5):
            self.assertIn(f"Opens at level {opens}", words)
        self.assertIn("level 2", words, "bean seeds aren't here yet")
        self.assertIn("seeds ×2", words)
        self.assertIn("Supplies", words)
        self.assertIn("Nothing harvested yet", words)

    def test_everything_open_at_the_top(self) -> None:
        sketch = drawn(Greenhouse())
        words = sketch.words()
        self.assertEqual(words.count("Empty pot"), STATIONS)
        self.assertFalse(any(word.startswith("Opens at") for word in words))

    def test_a_growing_pot_and_a_ripe_one(self) -> None:
        greenhouse = Greenhouse()
        greenhouse.pots[0] = growing()
        greenhouse.pots[1] = growing(Crop.TOMATO, 1.0)
        greenhouse.pots[1].weeds = 0.5
        sketch = drawn(greenhouse, selected=1, held=tool_for("weed"))
        words = sketch.words()
        self.assertIn("Lettuce", words)
        self.assertIn("Ripe", words)
        self.assertIn("Stand 2: Tomato", words)
        self.assertIn(holding_text("Pull weeds"), words)
        filled = [kwargs.get("fill") for kind, _args, kwargs in sketch.marks if kind == "box"]
        self.assertIn(LIGHT.primary_soft, filled, "the supply in hand stands out")

    def test_the_phone_draws_only_the_stands(self) -> None:
        sketch = drawn(Greenhouse(), TALL, selected=0)
        self.assertNotIn("Supplies", sketch.words())
        self.assertEqual(sketch.words().count("Empty pot"), STATIONS)

    def test_each_gauge_its_own_colour(self) -> None:
        shades = {nutrient_colour(n, DARK) for n in (None, *Nutrient)}
        self.assertEqual(len(shades), 4)

    def test_a_supplys_words(self) -> None:
        greenhouse = Greenhouse()
        pumpkin = tool_for("pumpkin")
        soil = tool_for("soil")
        assert pumpkin is not None and soil is not None
        self.assertEqual(tool_words(pumpkin, greenhouse, 1), ["Pumpkin", "level 6"])
        self.assertEqual(tool_words(pumpkin, greenhouse), ["Pumpkin", "seeds ×2"])
        self.assertEqual(tool_words(soil, greenhouse), ["Fresh", "soil"])


class WordsTests(unittest.TestCase):
    def test_what_a_pot_says(self) -> None:
        self.assertEqual(pot_title(Pot()), "Empty pot")
        self.assertIn("fresh soil comes with them", pot_status(Pot()))
        self.assertEqual(needs_text(Pot()), "")
        soil = Pot()
        soil.fill(0.0, 5.0)
        self.assertEqual(pot_title(soil), "Soil, nothing planted")
        self.assertEqual(pot_status(soil), "Plant some seeds here.")
        self.assertEqual(needs_text(soil), "Needs nothing right now.")
        soil.weeds = 0.5
        self.assertEqual(needs_text(soil), "Needs weeding.")
        pot = growing()
        self.assertIn("50% grown, growing", pot_status(pot))
        pot.water = 0.0
        self.assertIn("not growing", pot_status(pot))
        self.assertEqual(needs_text(pot), "Needs water.")
        self.assertIn("Tap it", pot_status(growing(growth=1.0), touch=True))

    def test_what_the_greenhouse_says(self) -> None:
        greenhouse = Greenhouse()
        self.assertEqual(note(greenhouse), "Nothing planted yet")
        greenhouse.harvested[Crop.CARROT] = 2
        greenhouse.pots[0] = growing()
        self.assertEqual(harvested_text(greenhouse), "2 harvested (2 carrot)")
        self.assertEqual(note(greenhouse), "2 harvested  ·  1 growing")
        self.assertIn("Tap pots", holding_text("Water", touch=True))
        self.assertEqual(harvest_text(Crop.BEAN), "Harvested a bean, and two of its seeds.")

    def test_what_the_gardener_says(self) -> None:
        self.assertEqual(gardener_text(Progress(5)), "Gardener 1 · 5/20 XP")
        top = gardener_text(Progress(xp_for(TOP)))
        self.assertEqual(top, f"Gardener {TOP} · everything's open")


if __name__ == "__main__":
    unittest.main()
