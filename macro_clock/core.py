"""Fail-closed publication-time replay for macro data."""
import csv
from decimal import Decimal, InvalidOperation
from datetime import datetime
from pathlib import Path


def instant(value: str) -> datetime:
    if not isinstance(value, str) or "T" not in value:
        raise ValueError("timestamp requires an ISO time and offset")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("timestamp requires a timezone offset")
    return stamp


def load_records(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def asof(records: list[dict[str, str]], series: str, cutoff: str,
         require_receipt: bool = False, reference_period: str | None = None) -> dict[str, str]:
    """Return the latest eligible vintage or an explicit ABSTAIN/CONFLICT."""
    limit = instant(cutoff)
    eligible = []
    for row in records:
        if row.get("series") != series or (reference_period and row.get("reference_period") != reference_period):
            continue
        published = instant(row["published_at"])
        if published > limit:
            continue
        if require_receipt:
            received = row.get("first_observed_at", "")
            if not received:
                return {"status": "ABSTAIN", "reason": "first_observed_at missing"}
            if instant(received) > limit:
                continue
        eligible.append(row)
    if not eligible:
        return {"status": "ABSTAIN", "reason": "no eligible vintage"}
    if len({row.get("reference_period") for row in eligible}) > 1:
        return {"status": "ABSTAIN", "reason": "select one reference period with --period"}
    latest_time = max(instant(row["published_at"]) for row in eligible)
    latest = [row for row in eligible if instant(row["published_at"]) == latest_time]
    values = set()
    for row in latest:
        if not all((row.get(k) or "").strip() for k in ("reference_period", "value", "release_id", "source_url")):
            return {"status": "ABSTAIN", "reason": "incomplete observation"}
        try:
            value = Decimal(row["value"])
            if not value.is_finite():
                raise ValueError
        except (InvalidOperation, ValueError):
            return {"status": "ABSTAIN", "reason": "invalid value"}
        values.add(value)
    if len(values) != 1:
        return {"status": "CONFLICT", "reason": "two values at one publication time"}
    # The pilot CSV encodes units in its two series names.
    keys = {frozenset((k, v) for k, v in row.items()
                      if k not in {"value", "published_at", "notes"}) for row in latest}
    if len(keys) != 1:
        return {"status": "CONFLICT", "reason": "different observation metadata"}
    if len(latest) > 1:
        units = [(latest[0].get(k) or "").strip() for k in ("unit", "units") if k in latest[0]]
        if (not units and series not in {"payroll_jobs", "retail_mom"}) or (
            units and (len(set(units)) != 1 or units[0].lower() in {"", "unknown", "n/a"})
        ):
            return {"status": "ABSTAIN", "reason": "unknown unit"}
    return {**latest[0], "status": "PASS"}
