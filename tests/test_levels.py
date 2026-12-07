"""Tests for the gardener's levels: experience from harvests, and what each level opens."""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from greenhouse.crops import Crop
from greenhouse.greenhouse import PLANT, STATIONS, WATER, Act, Greenhouse, build
from greenhouse.levels import (
    CROP_LEVELS,
    FIRST_STANDS,
    STEP,
    TOP,
    Progress,
    harvest_xp,
    level_for,
    stand_level,
    stand_open,
    stands_open,
    why_locked,
    xp_for,
    xp_of,
)
from greenhouse.record import Record

START = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)


class ExperienceTests(unittest.TestCase):
    def test_a_crop_teaches_as_many_hours_as_it_takes(self) -> None:
        self.assertEqual(xp_of(Crop.LETTUCE), 4)
        self.assertEqual(xp_of(Crop.PUMPKIN), 12)
        self.assertEqual(harvest_xp({Crop.LETTUCE: 2, Crop.TOMATO: 1}), 16)
        self.assertEqual(harvest_xp({}), 0)

    def test_each_level_a_little_further_than_the_last(self) -> None:
        self.assertEqual([xp_for(n) for n in (0, 1, 2, 3, 4)], [0, 0, STEP, 3 * STEP, 6 * STEP])
        self.assertEqual(level_for(0), 1)
        self.assertEqual(level_for(STEP - 1), 1)
        self.assertEqual(level_for(STEP), 2)
        self.assertEqual(level_for(10**9), TOP, "no further than everything open")
        self.assertEqual(xp_for(TOP + 5), xp_for(TOP))

    def test_progress_into_the_next_level(self) -> None:
        self.assertEqual(Progress(STEP + 5).into, (5, 2 * STEP))
        self.assertFalse(Progress(0).top)
        top = Progress(xp_for(TOP))
        self.assertTrue(top.top)
        self.assertEqual(top.into, (0, 0))
        greenhouse = Greenhouse()
        greenhouse.harvested[Crop.TOMATO] = 3
        self.assertEqual(Progress.of(greenhouse).xp, 24)


class OpeningTests(unittest.TestCase):
    def test_three_stands_to_start_and_one_a_level_after(self) -> None:
        self.assertEqual([stands_open(n) for n in range(7)], [3, 3, 4, 5, 6, 7, 7])
        self.assertEqual([stand_level(s) for s in range(STATIONS)], [1, 1, 1, 2, 3, 4, 5])
        for station in range(STATIONS):
            self.assertEqual(stands_open(stand_level(station)), max(FIRST_STANDS, station + 1))

    def test_everything_is_open_at_the_top(self) -> None:
        self.assertEqual(stands_open(TOP), STATIONS)
        self.assertTrue(all(level <= TOP for level in CROP_LEVELS.values()))
        self.assertEqual(set(CROP_LEVELS), set(Crop), "every crop comes at a level")

    def test_a_locked_stand_or_crop_says_when_it_opens(self) -> None:
        greenhouse = Greenhouse()
        self.assertIsNone(why_locked(Act(PLANT, 2, Crop.LETTUCE), 1, greenhouse))
        self.assertEqual(
            why_locked(Act(PLANT, 3, Crop.LETTUCE), 1, greenhouse),
            "Stand 4 opens at gardener level 2.",
        )
        self.assertEqual(
            why_locked(Act(PLANT, 0, Crop.PEPPER), 3, greenhouse),
            "Pepper seeds come at gardener level 4.",
        )
        self.assertIsNone(why_locked(Act(PLANT, 6, Crop.PUMPKIN), TOP, greenhouse))
        self.assertIsNone(why_locked(Act(WATER, 9), 1, greenhouse), "the greenhouse refuses that")

    def test_a_stand_in_use_stays_open_whatever_the_level(self) -> None:
        """A garden grown at a higher level (or synced in) is never shut away."""
        grown = build([Record(PLANT, START, {"station": 6, "crop": "pumpkin"})], START)
        self.assertIs(grown.pots[6].crop, Crop.PUMPKIN, "what's played through is never checked")
        self.assertTrue(stand_open(grown, 6, 1))
        self.assertIsNone(why_locked(Act(WATER, 6), 1, grown))
        self.assertFalse(stand_open(grown, 5, 1))


if __name__ == "__main__":
    unittest.main()
