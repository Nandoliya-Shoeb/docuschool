"""Auto academic year label (e.g. 2026 → 2026-27)."""

from __future__ import annotations

from datetime import date


def current_academic_year(on_date: date | None = None) -> str:
    """
    Running calendar year → academic year string.
    2026 → 2026-27, 2027 → 2027-28 (updates automatically each January).
    """
    d = on_date or date.today()
    start = d.year
    end_short = (start + 1) % 100
    return f'{start}-{end_short:02d}'
