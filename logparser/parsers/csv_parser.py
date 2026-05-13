"""CSV log parser for Windows Event Viewer exports."""

import csv
import datetime
from pathlib import Path
from typing import Any


class CSVParser:
    """Parser for CSV-exported event logs."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        """Parse a CSV file and return a list of EventRecord dicts."""
        events = []
        path = Path(filepath)
        if not path.exists():
            print(f"Warning: File not found: {filepath}")
            return events
        try:
            with path.open(encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        # Auto-detect common column names
                        ts = row.get("Date") or row.get("Time") or row.get("Timestamp") or ""
                        event_id = row.get("Event ID") or row.get("EventID") or "0"
                        level = row.get("Level") or row.get("Event Type") or "Information"
                        source = row.get("Source") or row.get("Source Name") or ""
                        message = row.get("Message") or row.get("Description") or ""
                        computer = row.get("Computer") or row.get("Machine") or ""
                        user = row.get("User") or row.get("Security ID") or ""
                        timestamp = None
                        if ts:
                            try:
                                timestamp = datetime.datetime.strptime(ts, "%m/%d/%Y %I:%M:%S %p")
                            except ValueError:
                                try:
                                    timestamp = datetime.datetime.fromisoformat(ts)
                                except ValueError:
                                    pass
                        events.append({
                            "timestamp": timestamp,
                            "event_id": int(event_id) if event_id.isdigit() else 0,
                            "level": level.strip(),
                            "source": source.strip(),
                            "message": message.strip(),
                            "computer": computer.strip(),
                            "user": user.strip(),
                        })
                    except Exception as e:
                        print(f"Warning: Skipped malformed row: {e}")
                        continue
        except Exception as e:
            print(f"Error parsing CSV: {e}")
        return events
