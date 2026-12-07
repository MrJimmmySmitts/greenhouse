"""The greenhouse's save on its own: everything done in it, one record each (no toolkit).

The greenhouse itself is worked out from the records, so they're all the save
holds. It's a JSON file on the device, kept with savekit: written whole each
time, and checked before it's used. A file too big, not JSON, of another shape,
or with a record that isn't one is refused, put aside as ``save.json.damaged``
(so nothing is lost), and the greenhouse starts afresh. Where it's kept:
:func:`save_dir`.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from savekit import check, jsonfile, place
from savekit.check import DamagedError

from greenhouse.crops import Crop, Nutrient
from greenhouse.greenhouse import ACTIONS, STATIONS
from greenhouse.record import Record

VERSION = 1
NAME = "save.json"
MOST_BYTES = 16 * 1024 * 1024  # about 120 bytes a record: over 100,000 of them
MOST_RECORDS = 100_000
LONGEST = 64  # characters in a uid or a key
CROP_KEYS = tuple(crop.key for crop in Crop)
NUTRIENT_KEYS = tuple(nutrient.key for nutrient in Nutrient)


@dataclass
class Save:
    """Everything the greenhouse keeps: what was done in it."""

    records: list[Record] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Return the save as JSON can hold it."""
        return {"version": VERSION, "records": [_written(record) for record in self.records]}

    @classmethod
    def from_dict(cls, data: object) -> Save:
        """Return the save ``data`` holds, checked.

        Raises:
            DamagedError: if it isn't a save of this version, each record one.
        """
        if not isinstance(data, dict):
            raise DamagedError("not a save")
        if data.get("version") != VERSION:
            raise DamagedError(f"version {data.get('version')!r}, not {VERSION}")
        found = check.items(data, "records", MOST_RECORDS)
        return cls([_read(item, index) for index, item in enumerate(found)])


def _written(record: Record) -> dict[str, Any]:
    return {
        "action": record.action,
        "at": record.at.isoformat(),
        "data": dict(record.data),
        "uid": record.uid,
    }


def _read(item: object, index: int) -> Record:
    where = f"record {index}"
    if not isinstance(item, dict):
        raise DamagedError(f"{where} isn't a record")
    data = check.table(item, "data", 3)
    return Record(
        action=check.choice(item.get("action"), f"{where}'s action", ACTIONS),
        at=_moment(item.get("at"), where),
        data=_data(data, where),
        uid=check.text(item.get("uid", ""), f"{where}'s uid", LONGEST),
    )


def _moment(value: object, where: str) -> datetime:
    text = check.text(value, f"{where}'s time", LONGEST)
    try:
        at = datetime.fromisoformat(text)
    except ValueError as error:
        raise DamagedError(f"{where}'s time isn't a time") from error
    if at.tzinfo is None or at.utcoffset() != UTC.utcoffset(at):
        raise DamagedError(f"{where}'s time isn't in UTC")
    return at


def _data(data: Mapping[str, Any], where: str) -> dict[str, Any]:
    unknown = sorted(set(data) - {"station", "crop", "nutrient"})
    if unknown:
        raise DamagedError(f"{where} has {unknown[0]!r}")
    found: dict[str, Any] = {"station": check.whole(data.get("station"), where, STATIONS - 1)}
    if "crop" in data:
        found["crop"] = check.choice(data["crop"], "crop", CROP_KEYS)
    if "nutrient" in data:
        found["nutrient"] = check.choice(data["nutrient"], "nutrient", NUTRIENT_KEYS)
    return found


def read(path: Path) -> Save:
    """Return the save at ``path`` (a new one if there's none).

    Raises:
        DamagedError: if it's there but can't be read as a save.
    """
    data = jsonfile.read(path, MOST_BYTES)
    return Save() if data is None else Save.from_dict(data)


def load(path: Path) -> tuple[Save, str]:
    """Return the save at ``path``, and ``""``; or, if it's damaged, a new one and why.

    A damaged save is moved aside (``save.json.damaged``), never deleted.
    """
    save, why = jsonfile.load(path, Save.from_dict, Save, MOST_BYTES)
    if why:
        return save, f"The save was damaged ({why}), so the greenhouse starts afresh."
    return save, ""


def store(path: Path, save: Save) -> None:
    """Write ``save`` to ``path`` whole (making its folder if needed)."""
    jsonfile.write(path, save.to_dict())


def save_dir(environ: Mapping[str, str] | None = None, platform: str = sys.platform) -> Path:
    """Return the folder the save is kept in on this device.

    ``GREENHOUSE_HOME`` wins (for trying it out with a throwaway save); then the
    phone's app storage; then ``%APPDATA%/Greenhouse`` on Windows, or
    ``$XDG_DATA_HOME/greenhouse`` (by default ``~/.local/share/greenhouse``)
    elsewhere (:func:`savekit.place.save_dir`).
    """
    return place.save_dir("GREENHOUSE_HOME", "Greenhouse", "greenhouse", environ, platform)
