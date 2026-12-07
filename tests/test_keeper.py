"""Tests for keeping the greenhouse up to date (the tracker) and on its own (the keeper)."""

from __future__ import annotations

import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

from greenhouse.crops import Crop, Nutrient
from greenhouse.greenhouse import FEED, HARVEST, PLANT, SPRAY, WATER, WEED, Act
from greenhouse.keeper import Keeper
from greenhouse.levels import STEP
from greenhouse.palette import DARK, LIGHT
from greenhouse.record import Record
from greenhouse.save import NAME, read
from greenhouse.tracker import Tracker

START = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)


class Clock:
    """A clock the test moves on by hand."""

    def __init__(self) -> None:
        self.at = START

    def __call__(self) -> datetime:
        return self.at

    def wait(self, hours: float) -> None:
        self.at += timedelta(hours=hours)


def planted(station: int, hours: float, uid: str) -> Record:
    at = START + timedelta(hours=hours)
    return Record(PLANT, at, {"station": station, "crop": "lettuce"}, uid)


class TrackerTests(unittest.TestCase):
    def test_it_moves_on_with_time_and_new_records(self) -> None:
        tracker = Tracker()
        records = [planted(0, 0, "a")]
        first = tracker.state(records, START + timedelta(hours=1))
        self.assertIs(first.pots[0].crop, Crop.LETTUCE)
        records.append(planted(1, 2, "b"))
        later = tracker.state(records, START + timedelta(hours=3))
        self.assertIs(later.pots[1].crop, Crop.LETTUCE)
        self.assertEqual(tracker.rebuilds, 1, "moved on, not worked out again")

    def test_a_record_from_before_works_it_out_again(self) -> None:
        tracker = Tracker()
        tracker.state([planted(0, 5, "a")], START + timedelta(hours=6))
        synced = tracker.state(
            [planted(0, 5, "a"), planted(2, 1, "z")], START + timedelta(hours=6)
        )
        self.assertIs(synced.pots[2].crop, Crop.LETTUCE)
        self.assertEqual(tracker.rebuilds, 2)


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / NAME
        self.said: list[str] = []
        self.clock = Clock()

    def keeper(self) -> Keeper:
        return Keeper(self.path, DARK, self.said.append, self.clock)

    @staticmethod
    def look_after(keeper: Keeper, station: int) -> None:
        """Do all a pot might want (what it doesn't is refused, and said)."""
        for action in (WATER, WEED, SPRAY):
            keeper.tend(Act(action, station))
        for nutrient in Nutrient:
            keeper.tend(Act(FEED, station, nutrient=nutrient))

    def test_what_is_done_is_kept_and_played_back(self) -> None:
        keeper = self.keeper()
        self.assertTrue(keeper.tend(Act(PLANT, 0, Crop.LETTUCE)))
        self.assertTrue(keeper.tend(Act(WATER, 0)))
        self.assertEqual([r.action for r in read(self.path).records], [PLANT, WATER])
        again = Keeper(self.path, LIGHT, self.said.append, self.clock)
        self.assertIs(again.state().pots[0].crop, Crop.LETTUCE)
        self.assertEqual(self.said, [])

    def test_a_refusal_is_said_and_not_kept(self) -> None:
        keeper = self.keeper()
        self.assertFalse(keeper.tend(Act(WATER, 0)))
        self.assertFalse(keeper.tend(Act(PLANT, 5, Crop.LETTUCE)))
        self.assertFalse(keeper.tend(Act(PLANT, 0, Crop.BEAN)))
        self.assertEqual(len(self.said), 3)
        self.assertIn("opens at gardener level", self.said[1])
        self.assertIn("seeds come at gardener level 2", self.said[2])
        self.assertFalse(self.path.exists(), "nothing written")

    def test_harvests_raise_the_gardener(self) -> None:
        keeper = self.keeper()
        self.assertEqual(keeper.level(), 1)
        for _ in range(STEP // 4):  # a lettuce gives 4
            self.assertTrue(keeper.tend(Act(PLANT, 0, Crop.LETTUCE)))
            for _hour in range(24):
                if keeper.tend(Act(HARVEST, 0)):
                    break
                self.look_after(keeper, 0)
                self.clock.wait(1)
            else:
                self.fail("the lettuce never ripened")
        self.assertEqual(keeper.progress.xp, STEP)
        self.assertEqual(keeper.level(), 2)
        self.assertTrue(keeper.tend(Act(PLANT, 3, Crop.BEAN)), "a new stand and new seeds")

    def test_a_damaged_save_is_said_and_put_aside(self) -> None:
        self.path.write_text("{", encoding="utf-8")
        keeper = self.keeper()
        keeper.say("hello")
        self.assertIn("starts afresh", self.said[0])
        self.assertEqual(self.said[1], "hello")
        self.assertTrue(self.path.with_name(NAME + ".damaged").exists())


if __name__ == "__main__":
    unittest.main()
