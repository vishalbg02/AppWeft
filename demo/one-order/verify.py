"""Run with Python 3.11+ in this folder. No network or external packages."""

import csv
import json
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

import fixed
import packing

ROOT = Path(__file__).resolve().parent
with (ROOT / "events.csv").open(encoding="utf-8") as f:
    events = list(csv.DictReader(f))


def one(variant, path, event):
    db = sqlite3.connect(path)
    try:
        variant.setup(db)
        variant.paid(db, events[event]["order_id"])
        return [
            r[0] for r in db.execute("SELECT order_id FROM dispatch ORDER BY rowid")
        ]
    finally:
        db.close()


def test(variant, directory):
    database = directory / (variant.__name__ + ".sqlite")
    # Each delivery starts a fresh Python process against the same file.
    snapshots = []
    for i in range(3):
        result = subprocess.check_output(
            [
                sys.executable,
                str(ROOT / "verify.py"),
                variant.__name__,
                str(database),
                str(i),
            ],
            text=True,
        )
        snapshots.append(json.loads(result))
    first, second = "BLR-1042", "BLR-1043"
    expected = [[first], [first], [first, second]]
    if variant is packing:
        expected = [[first], [first, first], [first, first, second]]
    if snapshots != expected:
        raise AssertionError(snapshots)
    print(f"{variant.__name__} after each delivery: {snapshots}")

    race = directory / (variant.__name__ + "-race.sqlite")
    db = sqlite3.connect(race)
    variant.setup(db)
    db.close()
    start = Barrier(10, timeout=10)

    def deliver(_):
        conn = sqlite3.connect(race, timeout=15)
        try:
            start.wait()
            variant.paid(conn, first)
        finally:
            conn.close()

    with ThreadPoolExecutor(10) as pool:
        list(pool.map(deliver, range(10)))
    db = sqlite3.connect(race)
    rows = db.execute("SELECT order_id FROM dispatch").fetchall()
    db.close()
    if rows != [(first,)] * (10 if variant is packing else 1):
        raise AssertionError(rows)
    print(
        f"{variant.__name__} after ten concurrent deliveries of the same event: {len(rows)}"
    )


if __name__ == "__main__":
    if len(sys.argv) == 4:
        print(
            json.dumps(
                one(
                    {"packing": packing, "fixed": fixed}[sys.argv[1]],
                    sys.argv[2],
                    int(sys.argv[3]),
                )
            )
        )
    else:
        with TemporaryDirectory() as directory:
            for variant in [packing, fixed]:
                test(variant, Path(directory))
        print(
            "PASS | duplicate reproduced and correction verified on fresh SQLite databases"
        )
