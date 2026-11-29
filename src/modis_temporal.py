"""Pure temporal utilities for MODIS 16-day composite weighting.

This module intentionally has no geospatial or remote-data dependencies so its
interval logic can be tested in lightweight CI environments.
"""
from __future__ import annotations

import datetime as dt
from typing import Any, Iterable


def item_interval(item: Any) -> tuple[dt.datetime, dt.datetime]:
    """Return a MODIS STAC item as a half-open UTC interval."""
    props = item.properties
    start = props.get("start_datetime") or props.get("datetime")
    if not start:
        raise ValueError(f"MODIS item has no start_datetime: {item.id}")
    start = dt.datetime.fromisoformat(start.replace("Z", "+00:00"))
    end = props.get("end_datetime")
    if end:
        # STAC end_datetime is inclusive through 23:59:59; add one second.
        end = dt.datetime.fromisoformat(end.replace("Z", "+00:00")) + dt.timedelta(seconds=1)
    else:
        end = start + dt.timedelta(days=16)
    return start, end


def overlap_days(item: Any, start: dt.datetime, end: dt.datetime) -> float:
    """Return the number of days that an item interval overlaps [start, end)."""
    item_start, item_end = item_interval(item)
    left, right = max(item_start, start), min(item_end, end)
    return max(0.0, (right - left).total_seconds() / 86400.0)


def effective_item_intervals(items: Iterable[Any]) -> list[list[Any]]:
    """Split overlapping adjacent composite intervals at their shared midpoint.

    MOD13Q1 intervals are usually contiguous, but year-boundary acquisitions can
    overlap (for example, the 2001 day-353 and 2002 day-001 composites). Assigning
    the overlap to both scenes double-counts calendar days. Midpoint partitioning
    gives each covered instant to one scene while preserving non-overlapping gaps.
    """
    intervals = [[item, *item_interval(item)] for item in items]
    intervals.sort(key=lambda row: row[1])
    for index in range(len(intervals) - 1):
        current_end = intervals[index][2]
        next_start = intervals[index + 1][1]
        if current_end > next_start:
            boundary = next_start + (current_end - next_start) / 2
            intervals[index][2] = boundary
            intervals[index + 1][1] = boundary
    return intervals


def deduplicate_items(items: Iterable[Any]) -> list[Any]:
    """Keep the latest-created Terra item for each tile/acquisition start."""
    latest_by_acquisition = {}
    for item in items:
        tile = (item.properties.get("modis:horizontal-tile"),
                item.properties.get("modis:vertical-tile"))
        start = item.properties.get("start_datetime") or item.properties.get("datetime")
        key = (tile, start)
        previous = latest_by_acquisition.get(key)
        item_version = (item.properties.get("created") or "", item.id)
        previous_version = ((previous.properties.get("created") or "", previous.id)
                            if previous is not None else ("", ""))
        if previous is None or item_version > previous_version:
            latest_by_acquisition[key] = item
    return list(latest_by_acquisition.values())
