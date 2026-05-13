"""Generic text log parser for syslog, IIS, Apache, and other formats."""

import datetime
import re
from pathlib import Path
from typing import Any


# Common log format patterns
PATTERNS = [
    # Syslog
    (
        r"^(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+(?P<source>\S+):\s+(?P<message>.*)$",
        "syslog",
    ),
    # IIS W3C
    (
        r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+(?P<source>\S+)\s+(?P<message>.*)$",
        "iis",
    ),
    # Generic timestamped
    (
        r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[\.,]?\d*)\s+(?P<level>\w+)?\s*(?P<message>.*)$",
        "generic",
    ),
    # Apache combined log (simplified)
    (
        r"^(?P<host>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+\"(?P<message>.*?)\"",
        "apache",
    ),
]


def _parse_timestamp(ts_str: str) -> datetime.datetime | None:
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%d/%b/%Y:%H:%M:%S %z",
        "%m/%d/%Y %I:%M:%S %p",
    ]
    for fmt in formats:
        try:
            return datetime.datetime.strptime(ts_str, fmt)
        except ValueError:
            continue
    return None


class TextParser:
    """Parser for generic text log files."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        """Parse a text log file and return a list of EventRecord dicts."""
        events = []
        path = Path(filepath)
        if not path.exists():
            print(f"Warning: File not found: {filepath}")
            return events
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception as e:
            print(f"Error reading file: {e}")
            return events

        # Auto-detect format from first 10 lines
        detected_pattern = None
        detected_type = "unknown"
        for line in lines[:10]:
            for pattern, ptype in PATTERNS:
                if re.match(pattern, line):
                    detected_pattern = re.compile(pattern)
                    detected_type = ptype
                    break
            if detected_pattern:
                break

        if not detected_pattern:
            print("Warning: Could not auto-detect log format. Falling back to line-by-line.")
            detected_pattern = re.compile(r"^(?P<message>.*)$")
            detected_type = "raw"

        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                match = detected_pattern.match(line)
                if not match:
                    continue
                groups = match.groupdict()
                ts = None
                if "timestamp" in groups:
                    ts = _parse_timestamp(groups["timestamp"])
                elif all(k in groups for k in ("month", "day", "time")):
                    year = datetime.datetime.now().year
                    ts_str = f"{year} {groups['month']} {groups['day']} {groups['time']}"
                    try:
                        ts = datetime.datetime.strptime(ts_str, "%Y %b %d %H:%M:%S")
                    except ValueError:
                        pass
                level = groups.get("level", "Information")
                if level.lower() in ("error", "err"):
                    level = "Error"
                elif level.lower() in ("warn", "warning"):
                    level = "Warning"
                elif level.lower() in ("info", "information"):
                    level = "Information"
                events.append({
                    "timestamp": ts,
                    "event_id": 0,
                    "level": level,
                    "source": groups.get("source", detected_type),
                    "message": groups.get("message", line),
                    "computer": groups.get("host", ""),
                    "user": "",
                })
            except Exception as e:
                print(f"Warning: Skipped malformed line: {e}")
                continue
        return events
