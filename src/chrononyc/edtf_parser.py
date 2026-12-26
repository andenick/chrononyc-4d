"""
Deterministic ISO 8601-2:2019 (Library of Congress EDTF) Parser -> PostgreSQL half-open '[)' daterange.
Prevents NULL -> +/-infinity unbounded query bugs in PostGIS / 3DCityDB temporal joins.
"""
from __future__ import annotations
import calendar
import re
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class EDTFInterval:
    edtf_raw: str
    earliest_possible: date
    latest_possible: date
    pg_daterange_half_open: str
    precision: str
    is_uncertain: bool
    is_approximate: bool


def _last_day(year: int, month: int) -> date:
    return date(year, month, calendar.monthrange(year, month)[1])


def _parse_single_token(token: str) -> tuple[date, date, str, bool, bool]:
    raw = token.strip()
    if not raw or raw in ("..", "unknown"):
        raise ValueError(f"Unbounded/unknown EDTF token '{token}' disallowed without explicit epoch cap")

    uncertain = "?" in raw or "%" in raw
    approx = "~" in raw or "%" in raw
    clean = raw.rstrip("?~%")

    # Exact YYYY-MM-DD
    m_day = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", clean)
    if m_day:
        d = date(int(m_day.group(1)), int(m_day.group(2)), int(m_day.group(3)))
        return d, d, "day", uncertain, approx

    # Exact or unspecified day YYYY-MM or YYYY-MM-XX
    m_mon = re.fullmatch(r"([0-9]{4})-([0-9]{2})(?:-XX)?", clean)
    if m_mon:
        y, mo = int(m_mon.group(1)), int(m_mon.group(2))
        return date(y, mo, 1), _last_day(y, mo), "month", uncertain, approx

    # Unspecified month/day YYYY-XX-XX or YYYY-XX
    m_yr_x = re.fullmatch(r"([0-9]{4})-XX(?:-XX)?", clean)
    if m_yr_x:
        y = int(m_yr_x.group(1))
        return date(y, 1, 1), date(y, 12, 31), "year", True, approx

    # Decade YYYX (ISO 8601-2:2019 uppercase X replaces legacy 'u')
    m_dec = re.fullmatch(r"([0-9]{3})X", clean)
    if m_dec:
        y0 = int(m_dec.group(1)) * 10
        return date(y0, 1, 1), date(y0 + 9, 12, 31), "circa_decade", True, True

    # Exact year YYYY
    m_yr = re.fullmatch(r"([0-9]{4})", clean)
    if m_yr:
        y = int(m_yr.group(1))
        prec = "circa_decade" if approx else "year"
        return date(y, 1, 1), date(y, 12, 31), prec, uncertain, approx

    raise ValueError(f"Unsupported ISO 8601-2:2019 EDTF expression: '{token}'")


def parse_edtf(expr: str) -> EDTFInterval:
    """Parse an ISO 8601-2:2019 EDTF string into a bounded half-open '[)' PostgreSQL daterange."""
    s = expr.strip()
    if not s:
        raise ValueError("Empty EDTF expression")

    # Set representation [YYYY..YYYY] (one of) or {YYYY..YYYY} (all of)
    m_set = re.fullmatch(r"[\[{]([^.]+)\.\.([^\]}]+)[\]}]", s)
    if m_set:
        d_start, _, _, u1, a1 = _parse_single_token(m_set.group(1))
        _, d_end, _, u2, a2 = _parse_single_token(m_set.group(2))
        if d_end < d_start:
            raise ValueError(f"Inverted EDTF set range: {s}")
        upper_excl = d_end + timedelta(days=1)
        return EDTFInterval(
            edtf_raw=s,
            earliest_possible=d_start,
            latest_possible=d_end,
            pg_daterange_half_open=f"[{d_start.isoformat()},{upper_excl.isoformat()})",
            precision="range",
            is_uncertain=u1 or u2 or s.startswith("["),
            is_approximate=a1 or a2,
        )

    # Interval start/end
    if "/" in s:
        left, right = s.split("/", 1)
        d_start, _, _, u1, a1 = _parse_single_token(left)
        _, d_end, _, u2, a2 = _parse_single_token(right)
        if d_end < d_start:
            raise ValueError(f"Inverted EDTF interval: {s}")
        upper_excl = d_end + timedelta(days=1)
        return EDTFInterval(
            edtf_raw=s,
            earliest_possible=d_start,
            latest_possible=d_end,
            pg_daterange_half_open=f"[{d_start.isoformat()},{upper_excl.isoformat()})",
            precision="range",
            is_uncertain=u1 or u2,
            is_approximate=a1 or a2,
        )

    d_start, d_end, prec, unc, app = _parse_single_token(s)
    upper_excl = d_end + timedelta(days=1)
    return EDTFInterval(
        edtf_raw=s,
        earliest_possible=d_start,
        latest_possible=d_end,
        pg_daterange_half_open=f"[{d_start.isoformat()},{upper_excl.isoformat()})",
        precision=prec,
        is_uncertain=unc,
        is_approximate=app,
    )
