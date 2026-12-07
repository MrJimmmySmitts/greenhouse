"""Tests for the greenhouse's rules: a pot, the greenhouse worked out from its records."""

from __future__ import annotations

import json
import math
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from greenhouse.crops import Crop, Nutrient
from greenhouse.greenhouse import (
    FEED,
    HARVEST,
    PLANT,
    SEEDS_BACK,
    SOIL,
    SPRAY,
    START_SEEDS,
    STATIONS,
    WATER,
    WEED,
    Act,
    Greenhouse,
    build,
)
from greenhouse.pot import BUGS_AFTER, STOPS_AT, WATER_HOURS, WEEDS_AFTER, Pot
from greenhouse.record import Record

START = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
N, P, K = Nutrient.NITROGEN, Nutrient.PHOSPHORUS, Nutrient.POTASSIUM
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "shed_entries_v1.json"


def record(action: str, hours: float, station: int = 0, **data: str) -> Record:
    at = START + timedelta(hours=hours)
    return Record(action, at, {"station": station, **data}, uid=f"{action}{hours}{station}")


def potted(crop: Crop = Crop.LETTUCE) -> Pot:
    pot = Pot()
    pot.fill(0.0, 100.0)
    pot.plant(crop, 0.0, 100.0)
    pot.give_water()
    return pot


def wait(pot: Pot, hours: float, start: float = 0.0) -> None:
    for step in range(round(hours * 12)):
        pot.wait(start + step / 12, 1 / 12)


class PotTests(unittest.TestCase):
    def test_fresh_soil_is_rich_and_a_healthy_plant_ripens_on_time(self) -> None:
        pot = potted(Crop.LETTUCE)
        self.assertEqual(pot.nutrients, dict.fromkeys(Nutrient, 1.0))
        self.assertEqual(pot.health(), 1.0)
        wait(pot, Crop.LETTUCE.hours - 0.5)
        self.assertFalse(pot.ripe)
        wait(pot, 0.5, Crop.LETTUCE.hours - 0.5)
        self.assertTrue(pot.ripe)

    def test_a_crop_uses_most_of_its_hungriest_nutrient(self) -> None:
        pot = potted(Crop.CARROT)
        self.assertEqual(max(Crop.CARROT.uses, key=Crop.CARROT.uses.__getitem__), P)
        for hour in range(int(Crop.CARROT.hours) + 1):
            pot.give_water()
            wait(pot, 1, hour)
        self.assertTrue(pot.ripe)
        self.assertAlmostEqual(pot.nutrients[P], 1 - Crop.CARROT.uses[P])
        self.assertGreater(pot.nutrients[N], pot.nutrients[P])

    def test_every_crop_leaves_its_soil_able_to_grow_another_once_fed(self) -> None:
        for crop in Crop:
            with self.subTest(crop.label):
                self.assertEqual(len(crop.uses), 3)
                self.assertTrue(all(0 < use <= 0.8 for use in crop.uses.values()))
                self.assertIs(Crop.from_key(crop.key), crop)
        self.assertIsNone(Crop.from_key("turnip"))
        self.assertIs(Nutrient.from_key("k"), K)
        self.assertIsNone(Nutrient.from_key(None))

    def test_a_dry_plant_slows_to_a_stop_but_never_dies(self) -> None:
        pot = potted(Crop.TOMATO)
        wait(pot, WATER_HOURS + 1)
        self.assertEqual(pot.water, 0.0)
        self.assertEqual(pot.speed(), 0.0)
        self.assertEqual(pot.needs()[0], "water")
        stuck = pot.growth
        wait(pot, 48, WATER_HOURS + 1)
        self.assertEqual(pot.growth, stuck, "it waits")
        self.assertEqual(pot.crop, Crop.TOMATO, "still there")
        pot.give_water()
        wait(pot, 1, 100)
        self.assertGreater(pot.growth, stuck, "and grows again at once")

    def test_health_is_the_weakest_factor_and_sets_the_speed(self) -> None:
        pot = potted()
        pot.nutrients[N] = 0.1
        self.assertAlmostEqual(pot.health(), 0.5)
        self.assertEqual(pot.needs(), ["nitrogen"])
        self.assertAlmostEqual(pot.speed(), (0.5 - STOPS_AT) / (1 - STOPS_AT))
        pot.feed(N)
        self.assertAlmostEqual(pot.nutrients[N], 0.6)
        pot.bugs = 1.0
        self.assertAlmostEqual(pot.health(), 0.3)
        self.assertEqual(pot.speed(), 0.0)

    def test_weeds_and_bugs_come_when_due_and_fill_up(self) -> None:
        pot = Pot()
        pot.fill(0.0, 2.0)
        pot.plant(Crop.LETTUCE, 0.0, 3.0)
        wait(pot, 2)
        self.assertEqual((pot.weeds, pot.bugs), (0.0, 0.0))
        wait(pot, 2, 2)
        self.assertGreater(pot.weeds, pot.bugs)
        self.assertGreater(pot.bugs, 0)
        wait(pot, 24, 4)
        self.assertEqual((pot.weeds, pot.bugs), (1.0, 1.0))
        self.assertTrue(pot.settled, "a neglected pot stops changing")
        pot.pull_weeds(28, 5)
        pot.spray(28)
        self.assertEqual((pot.weeds, pot.bugs), (0.0, 0.0))
        self.assertEqual(pot.bugs_due, 28 + 6)

    def test_harvest_keeps_the_used_soil(self) -> None:
        pot = potted()
        self.assertIsNone(pot.harvest(), "not ripe yet")
        pot.growth = 1.0
        pot.nutrients[N] = 0.2
        self.assertIs(pot.harvest(), Crop.LETTUCE)
        self.assertIsNone(pot.crop)
        self.assertTrue(pot.soil)
        self.assertEqual(pot.nutrients[N], 0.2)


class GreenhouseTests(unittest.TestCase):
    def test_it_starts_with_empty_pots_and_a_packet_of_seeds(self) -> None:
        greenhouse = build([], START)
        self.assertEqual(len(greenhouse.pots), STATIONS)
        self.assertFalse(any(pot.soil for pot in greenhouse.pots))
        self.assertEqual(greenhouse.seeds, dict.fromkeys(Crop, START_SEEDS))
        self.assertEqual(greenhouse.total_harvested, 0)

    def test_planting_pots_the_seed_in_fresh_soil(self) -> None:
        greenhouse = build([record(PLANT, 0, 3, crop="carrot")], START)
        pot = greenhouse.pots[3]
        self.assertTrue(pot.soil)
        self.assertIs(pot.crop, Crop.CARROT)
        self.assertEqual(greenhouse.seeds[Crop.CARROT], START_SEEDS - 1)
        self.assertTrue(WEEDS_AFTER[0] <= pot.weeds_due - greenhouse.clock <= WEEDS_AFTER[1])
        self.assertTrue(BUGS_AFTER[0] <= pot.bugs_due - greenhouse.clock <= BUGS_AFTER[1])

    def test_a_whole_crop_from_seed_to_harvest(self) -> None:
        records = [record(PLANT, 0, crop="lettuce"), record(WATER, 0)]
        records += [record(WATER, h) for h in (2, 4)]
        records.append(record(HARVEST, 4.5))
        greenhouse = build(records, START + timedelta(hours=5))
        self.assertEqual(greenhouse.harvested[Crop.LETTUCE], 1)
        self.assertEqual(greenhouse.seeds[Crop.LETTUCE], START_SEEDS - 1 + SEEDS_BACK)
        self.assertIsNone(greenhouse.pots[0].crop)

    def test_what_cant_be_done_is_refused_and_ignored(self) -> None:
        greenhouse = build([record(PLANT, 0, crop="lettuce")], START)
        cases = {
            Act(PLANT, 0, Crop.TOMATO): "already growing",
            Act(PLANT, 1): "Pick a packet",
            Act(WATER, 1): "nothing planted",
            Act(FEED, 1, nutrient=N): "no soil",
            Act(FEED, 0, nutrient=N): "plenty of nitrogen",
            Act(FEED, 0): "Pick a feed",
            Act(WEED, 0): "no weeds",
            Act(SPRAY, 2): "no plant",
            Act(HARVEST, 0): "isn't ready yet (0% grown)",
            Act(HARVEST, 1): "nothing there to harvest",
            Act(SOIL, 0): "Harvest the plant",
            Act(WATER, 9): "no stand",
            Act("dance", 0): "can't be done in the greenhouse",
        }
        for act, words in cases.items():
            reason = greenhouse.why_not(act)
            self.assertIsNotNone(reason, act)
            self.assertIn(words, reason or "")
        self.assertIsNone(greenhouse.why_not(Act(WATER, 0)))
        out = [record(PLANT, h, h, crop="tomato") for h in range(START_SEEDS + 1)]
        greenhouse = build(out, START + timedelta(hours=5))
        self.assertEqual(greenhouse.seeds[Crop.TOMATO], 0)
        self.assertIsNone(greenhouse.pots[START_SEEDS].crop, "no seed left for the third")
        self.assertIn("no tomato seeds", greenhouse.why_not(Act(PLANT, 5, Crop.TOMATO)) or "")

    def test_a_well_watered_pot_needs_no_more(self) -> None:
        greenhouse = build([record(PLANT, 0, crop="lettuce"), record(WATER, 0)], START)
        self.assertIn("well watered", greenhouse.why_not(Act(WATER, 0)) or "")

    def test_bad_records_are_skipped(self) -> None:
        odd = [
            Record("dance", START, {"station": 0}),
            Record(PLANT, START, {"station": "x", "crop": "lettuce"}),
            Record(PLANT, START, {"station": 0, "crop": "turnip"}),
        ]
        greenhouse = build(odd, START)
        self.assertEqual(greenhouse.growing, 0)

    def test_pests_spread_to_the_stands_either_side(self) -> None:
        crops = {2: "lettuce", 3: "carrot", 4: "tomato"}
        records = [record(PLANT, 0, s, crop=crop) for s, crop in crops.items()]
        greenhouse = build(records, START + timedelta(hours=30))
        self.assertEqual([greenhouse.pots[s].weeds for s in (2, 3, 4)], [1.0, 1.0, 1.0])
        self.assertEqual(greenhouse.pots[5].weeds, 0.0, "no soil there")
        lone = Greenhouse()
        lone.wait(0)
        lone.pots[3].fill(0, 1.0)
        lone.pots[4].fill(0, 1000.0)
        lone.wait(6)
        self.assertGreater(lone.pots[4].weeds, 0, "caught from its neighbour long before its own")

    def test_every_device_works_out_the_same_greenhouse(self) -> None:
        records = [record(PLANT, 0, s, crop="tomato") for s in (0, 6)]
        records.append(record(WATER, 1, 0))
        one = build(records, START + timedelta(hours=9))
        two = build(list(reversed(records)), START + timedelta(hours=9))
        self.assertEqual(one.pots, two.pots)

    def test_an_act_is_recorded_as_it_is_read(self) -> None:
        act = Act(FEED, 4, nutrient=K)
        again = Act.of(Record(FEED, START, act.data()))
        self.assertEqual(again, act)
        self.assertEqual(Act(PLANT, 1, Crop.BEAN).data(), {"station": 1, "crop": "bean"})


def _number(value: float) -> float | None:
    return None if math.isinf(value) else round(value, 9)


class ContractTests(unittest.TestCase):
    """Number Go Up's Garden Shed grew gardens from its ledger; they must grow the same here."""

    def test_the_apps_shed_entries_work_out_the_same(self) -> None:
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        records = [
            Record(e["action"], datetime.fromisoformat(e["at"]), e["data"], e["uid"])
            for e in fixture["entries"]
        ]
        greenhouse = build(records, datetime.fromisoformat(fixture["until"]))
        expected: dict[str, Any] = fixture["expected"]
        old_crops = [Crop.LETTUCE, Crop.CARROT, Crop.TOMATO]
        self.assertEqual({c.key: greenhouse.seeds[c] for c in old_crops}, expected["seeds"])
        harvested = {c.key: greenhouse.harvested[c] for c in old_crops}
        self.assertEqual(harvested, expected["harvested"])
        for index, (pot, want) in enumerate(zip(greenhouse.pots, expected["pots"], strict=True)):
            with self.subTest(stand=index):
                found = {
                    "soil": pot.soil,
                    "crop": pot.crop.key if pot.crop else None,
                    "growth": _number(pot.growth),
                    "water": _number(pot.water),
                    "nutrients": {n.key: _number(v) for n, v in pot.nutrients.items()},
                    "weeds": _number(pot.weeds),
                    "bugs": _number(pot.bugs),
                    "weeds_due": _number(pot.weeds_due),
                    "bugs_due": _number(pot.bugs_due),
                }
                self.assertEqual(found, want)


if __name__ == "__main__":
    unittest.main()
