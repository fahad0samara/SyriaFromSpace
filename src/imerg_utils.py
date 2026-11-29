"""Small, testable unit helpers for monthly IMERG rate-to-accumulation conversion."""
from __future__ import annotations

import calendar
import math


def month_hours(year: int, month: int) -> int:
    """Return the exact number of UTC hours in a Gregorian calendar month."""
    return calendar.monthrange(int(year), int(month))[1] * 24


def monthly_accumulation(rate_mm_hr: float, year: int, month: int) -> float:
    """Convert IMERG monthly mean precipitation rate (mm/hr) to monthly depth (mm)."""
    value = float(rate_mm_hr)
    if not math.isfinite(value) or value < 0:
        return math.nan
    return value * month_hours(year, month)
