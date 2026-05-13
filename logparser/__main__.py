"""CLI entry point for log-parser-cli."""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

from .analyzers import summarize, timeline
from .filters import FilterEngine
from .formatters import format_csv, format_html, format_json, format_table
from .parsers import CSVParser, EVTXParser, TextParser


def _detect_parser(filepath: str):
    ext = Path(filepath).suffix.lower()
    if ext == ".evtx":
        return EVTXParser()
    if ext == ".csv":
        return CSVParser()
    return TextParser()


def _parse_date(date_str: str) -> datetime:
    if date_str.endswith("d"):
        days = int(date_str[:-1])
        return datetime.now() - timedelta(days=days)
    return datetime.strptime(date_str, "%Y-%m-%d")


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse, filter, and summarize log files.")
    parser.add_argument("filepath", help="Path to the log file")
    parser.add_argument("--format", choices=["table", "json", "csv", "html"], default="table", help="Output format")
    parser.add_argument("--output", help="Output file path")
    parser.add_argument("--event-id", help="Filter by event ID(s), comma-separated")
    parser.add_argument("--level", help="Filter by level(s): info, warning, error, critical")
    parser.add_argument("--source", help="Filter by source name (partial match)")
    parser.add_argument("--since", help="Filter events after date (YYYY-MM-DD or Nd)")
    parser.add_argument("--until", help="Filter events before date (YYYY-MM-DD)")
    parser.add_argument("--keyword", help="Search message text")
    parser.add_argument("--summary", action="store_true", help="Show summary statistics")
    parser.add_argument("--top", type=int, help="Limit output to top N events")
    args = parser.parse_args()

    # Parse
    p = _detect_parser(args.filepath)
    events = p.parse(args.filepath)

    # Filter
    fe = FilterEngine()
    if args.event_id:
        fe.by_event_id([int(x) for x in args.event_id.split(",")])
    if args.level:
        level_map = {"info": "Information", "warning": "Warning", "error": "Error", "critical": "Critical"}
        levels = [level_map.get(l.lower(), l) for l in args.level.split(",")]
        fe.by_level(levels)
    if args.source:
        fe.by_source(args.source.split(","))
    if args.since or args.until:
        start = _parse_date(args.since) if args.since else datetime.min
        end = _parse_date(args.until) if args.until else datetime.max
        fe.by_date_range(start, end)
    if args.keyword:
        fe.by_keyword(args.keyword)
    events = fe.apply(events)

    if args.top:
        events = events[: args.top]

    # Output
    if args.summary:
        stats = summarize(events)
        print(f"Total: {stats['total_events']}")
        print(f"By Level: {stats['events_by_level']}")
        print(f"By Source: {stats['events_by_source']}")
    else:
        if args.format == "table":
            format_table(events)
        elif args.format == "json":
            out = format_json(events)
            if args.output:
                Path(args.output).write_text(out)
            else:
                print(out)
        elif args.format == "csv":
            if not args.output:
                print("--output required for CSV format")
                return 1
            format_csv(events, args.output)
        elif args.format == "html":
            if not args.output:
                print("--output required for HTML format")
                return 1
            format_html(events, summarize(events), args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
