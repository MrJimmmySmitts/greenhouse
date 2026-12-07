"""Tests for the greenhouse's save: kept whole, read back, and anything hostile refused."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from savekit.check import DamagedError

from greenhouse.record import Record
from greenhouse.save import MOST_BYTES, NAME, Save, load, read, save_dir, store

AT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
GOOD = Record("plant", AT, {"station": 2, "crop": "bean"}, "a1")


class SaveTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / NAME

    def test_kept_whole_and_read_back(self) -> None:
        self.assertEqual(read(self.path).records, [], "none yet: a new save")
        fed = Record("feed", AT, {"station": 0, "nutrient": "k"}, "b2")
        store(self.path, Save([GOOD, fed]))
        self.assertEqual(read(self.path).records, [GOOD, fed])
        self.assertEqual(load(self.path), (Save([GOOD, fed]), ""))

    def test_hostile_saves_are_refused(self) -> None:
        good = Save([GOOD]).to_dict()
        record = good["records"][0]

        def but(**changes: Any) -> dict[str, Any]:
            return {**good, "records": [{**record, **changes}]}

        cases: dict[str, object] = {
            "not a save": [],
            "another version": {**good, "version": 2},
            "records not a list": {**good, "records": {}},
            "a record not a record": {**good, "records": ["plant"]},
            "an unknown action": but(action="dance"),
            "SQL for an action": but(action="plant'; DROP TABLE ledger;--"),
            "a time that isn't one": but(at="yesterday"),
            "a time with no zone": but(at="2026-12-05T08:00:00"),
            "a time not in UTC": but(at="2026-12-05T08:00:00+10:00"),
            "a number for a time": but(at=12),
            "a stand that isn't there": but(data={"station": 7}),
            "a stand that isn't a number": but(data={"station": "0"}),
            "a flag for a stand": but(data={"station": True}),
            "an unknown crop": but(data={"station": 0, "crop": "turnip"}),
            "an unknown nutrient": but(data={"station": 0, "nutrient": "x"}),
            "something else in the data": but(data={"station": 0, "where": "here"}),
            "too much data": but(data={"station": 0, "a": 1, "b": 2, "c": 3}),
            "a long uid": but(uid="u" * 65),
        }
        for name, data in cases.items():
            with self.subTest(name), self.assertRaises(DamagedError):
                Save.from_dict(data)

    def test_a_damaged_save_is_put_aside_and_said(self) -> None:
        for content in (b"{", b" " * (MOST_BYTES + 1), json.dumps({"version": 9}).encode()):
            with self.subTest(content[:10]):
                self.path.write_bytes(content)
                save, why = load(self.path)
                self.assertEqual(save.records, [])
                self.assertIn("starts afresh", why)
                self.assertTrue(self.path.with_name(NAME + ".damaged").exists())
                with self.assertRaises(DamagedError):
                    read(self.path.with_name(NAME + ".damaged"))

    def test_where_it_is_kept(self) -> None:
        own = save_dir({"GREENHOUSE_HOME": "here", "APPDATA": "x"}, "win32")
        self.assertEqual(own, Path("here"))
        self.assertEqual(save_dir({"APPDATA": "/a"}, "win32"), Path("/a/Greenhouse"))
        self.assertEqual(save_dir({"XDG_DATA_HOME": "/d"}, "linux"), Path("/d/greenhouse"))


if __name__ == "__main__":
    unittest.main()
