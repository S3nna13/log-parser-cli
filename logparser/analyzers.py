"""Statistical analysis and pattern detection for log events."""

from collections import Counter
from datetime import datetime, timedelta
from typing import Any


def summarize(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate summary statistics from events."""
    total = len(events)
    timestamps = [e["timestamp"] for e in events if e.get("timestamp")]
    date_range = {"earliest": min(timestamps) if timestamps else None, "latest": max(timestamps) if timestamps else None}
    by_level = Counter(e.get("level", "Unknown") for e in events)
    by_source = Counter(e.get("source", "Unknown") for e in events)
    by_hour = Counter(e["timestamp"].hour for e in events if e.get("timestamp"))
    event_ids = Counter((e.get("event_id", 0), e.get("message", "")[:80]) for e in events)
    most_frequent = [
        {"event_id": eid, "count": count, "sample_message": msg}
        for (eid, msg), count in event_ids.most_common(10)
    ]
    # Error burst detection
    error_bursts = []
    if timestamps:
        sorted_ts = sorted(timestamps)
        avg_interval = (sorted_ts[-1] - sorted_ts[0]).total_seconds() / max(len(sorted_ts) - 1, 1)
        errors = [e["timestamp"] for e in events if e.get("level", "").lower() in ("error", "critical")]
        if errors and avg_interval > 0:
            sorted_errors = sorted(errors)
            for i in range(len(sorted_errors) - 1):
                interval = (sorted_errors[i + 1] - sorted_errors[i]).total_seconds()
                if interval < avg_interval / 2:
                    error_bursts.append(sorted_errors[i])
    return {
        "total_events": total,
        "date_range": date_range,
        "events_by_level": dict(by_level),
        "events_by_source": dict(by_source.most_common(10)),
        "events_by_hour": dict(by_hour),
        "most_frequent_event_ids": most_frequent,
        "error_burst_detection": error_bursts,
    }


def timeline(events: list[dict[str, Any]], interval: str = "hour") -> list[dict[str, Any]]:
    """Generate a timeline of events grouped by interval."""
    from collections import defaultdict

    buckets: dict[str, dict[str, Any]] = defaultdict(lambda: {"period": "", "total": 0, "errors": 0, "warnings": 0})
    for e in events:
        ts = e.get("timestamp")
        if not ts:
            continue
        if interval == "hour":
            key = ts.strftime("%Y-%m-%d %H:00")
        elif interval == "day":
            key = ts.strftime("%Y-%m-%d")
        else:
            key = ts.strftime("%Y-%m-%d %H:00")
        buckets[key]["period"] = key
        buckets[key]["total"] += 1
        level = e.get("level", "").lower()
        if level in ("error", "critical"):
            buckets[key]["errors"] += 1
        elif level == "warning":
            buckets[key]["warnings"] += 1
    return sorted(buckets.values(), key=lambda x: x["period"])
