"""Regression tests for MOD13Q1 interval handling and STAC version deduplication."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from build_monthly_climate_vegetation import (
    item_interval, overlap_days, deduplicate_items, effective_item_intervals,
)


def item(item_id, created, start, end, tile=(20, 5)):
    return SimpleNamespace(
        id=item_id,
        properties={
            "created": created,
            "start_datetime": start,
            "end_datetime": end,
            "modis:horizontal-tile": tile[0],
            "modis:vertical-tile": tile[1],
        },
    )


class ModisMonthlyTemporalWeightTests(unittest.TestCase):
    def test_inclusive_stac_end_is_converted_to_exact_sixteen_day_interval(self):
        scene = item(
            "MOD13Q1.A2024305.h20v05.061.test",
            "2024-11-01T00:00:00Z",
            "2024-10-31T00:00:00Z",
            "2024-11-15T23:59:59Z",
        )
        start, end = item_interval(scene)
        self.assertEqual((end - start).total_seconds(), 16 * 86400)

    def test_adjacent_scenes_do_not_double_count_boundary_days(self):
        first = item(
            "first", "2024-11-01T00:00:00Z",
            "2024-10-31T00:00:00Z", "2024-11-15T23:59:59Z",
        )
        second = item(
            "second", "2024-11-17T00:00:00Z",
            "2024-11-16T00:00:00Z", "2024-12-01T23:59:59Z",
        )
        month_start = datetime(2024, 11, 1, tzinfo=timezone.utc)
        month_end = datetime(2024, 12, 1, tzinfo=timezone.utc)
        self.assertAlmostEqual(
            overlap_days(first, month_start, month_end)
            + overlap_days(second, month_start, month_end),
            30.0,
            places=6,
        )

    def test_overlapping_year_boundary_composites_never_exceed_calendar_days(self):
        previous_year = item(
            "day-353", "2020-03-01T00:00:00Z",
            "2001-12-19T00:00:00Z", "2002-01-03T23:59:59Z",
        )
        new_year = item(
            "day-001", "2020-03-02T00:00:00Z",
            "2002-01-01T00:00:00Z", "2002-01-16T23:59:59Z",
        )
        next_composite = item(
            "day-017", "2020-03-03T00:00:00Z",
            "2002-01-17T00:00:00Z", "2002-02-01T23:59:59Z",
        )
        month_start = datetime(2002, 1, 1, tzinfo=timezone.utc)
        month_end = datetime(2002, 2, 1, tzinfo=timezone.utc)
        intervals = effective_item_intervals([previous_year, new_year, next_composite])
        total = sum(
            max(0.0, (min(end, month_end) - max(start, month_start)).total_seconds() / 86400.0)
            for _, start, end in intervals
        )
        self.assertAlmostEqual(total, 31.0, places=6)

    def test_latest_created_duplicate_is_retained_per_tile_and_start(self):
        older = item("older", "2024-12-03T16:57:03Z",
                     "2024-11-16T00:00:00Z", "2024-12-01T23:59:59Z")
        newer = item("newer", "2025-01-06T06:30:05Z",
                     "2024-11-16T00:00:00Z", "2024-12-01T23:59:59Z")
        other_tile = item("other-tile", "2024-12-04T00:00:00Z",
                          "2024-11-16T00:00:00Z", "2024-12-01T23:59:59Z",
                          tile=(21, 5))
        retained = deduplicate_items([older, newer, other_tile])
        self.assertEqual({x.id for x in retained}, {"newer", "other-tile"})


if __name__ == "__main__":
    unittest.main()
