"""Output formatting functions for log events."""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table


def format_table(events: list[dict[str, Any]]) -> None:
    """Print events as a colored terminal table."""
    console = Console()
    table = Table(title="Log Events")
    table.add_column("Timestamp", style="cyan", no_wrap=True)
    table.add_column("Level", style="bold")
    table.add_column("Event ID", justify="right")
    table.add_column("Source", style="magenta")
    table.add_column("Message", style="green")

    level_colors = {
        "Error": "red",
        "Critical": "red",
        "Warning": "yellow",
        "Information": "blue",
    }

    for e in events:
        ts = e.get("timestamp")
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if ts else "N/A"
        level = e.get("level", "Unknown")
        color = level_colors.get(level, "white")
        table.add_row(
            ts_str,
            f"[{color}]{level}[/{color}]",
            str(e.get("event_id", 0)),
            e.get("source", ""),
            e.get("message", "")[:80],
        )
    console.print(table)


def format_json(events: list[dict[str, Any]]) -> str:
    """Format events as a JSON string."""
    serializable = []
    for e in events:
        copy = dict(e)
        if copy.get("timestamp"):
            copy["timestamp"] = copy["timestamp"].isoformat()
        serializable.append(copy)
    return json.dumps(serializable, indent=2, default=str)


def format_csv(events: list[dict[str, Any]], output_path: str) -> None:
    """Write events to a CSV file."""
    if not events:
        return
    keys = ["timestamp", "event_id", "level", "source", "message", "computer", "user"]
    with Path(output_path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for e in events:
            row = dict(e)
            if row.get("timestamp"):
                row["timestamp"] = row["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow(row)


def format_html(events: list[dict[str, Any]], summary: dict[str, Any], output_path: str) -> None:
    """Write events and summary to an HTML report."""
    rows = ""
    for e in events:
        ts = e.get("timestamp")
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if ts else "N/A"
        level = e.get("level", "Unknown")
        color = {"Error": "#c0392b", "Critical": "#c0392b", "Warning": "#e67e22", "Information": "#2980b9"}.get(level, "#333")
        rows += f"<tr><td>{ts_str}</td><td style='color:{color}'>{level}</td><td>{e.get('event_id',0)}</td><td>{e.get('source','')}</td><td>{e.get('message','')[:100]}</td></tr>\n"

    html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Log Report</title>
<style>body{{font-family:Arial,sans-serif;margin:40px;background:#f5f5f5}}
.header{{background:#2c3e50;color:#fff;padding:20px;border-radius:8px}}
table{{width:100%;border-collapse:collapse;margin-top:20px;background:#fff}}
th,td{{padding:10px;text-align:left;border-bottom:1px solid #ddd}}
th{{background:#34495e;color:#fff}}
tr:hover{{background:#f9f9f9}}
</style></head><body>
<div class="header"><h1>Log Report</h1><p>Total Events: {summary.get('total_events',0)}</p></div>
<table><tr><th>Timestamp</th><th>Level</th><th>Event ID</th><th>Source</th><th>Message</th></tr>
{rows}</table></body></html>"""
    Path(output_path).write_text(html, encoding="utf-8")
