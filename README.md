# log-parser-cli

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A CLI tool for parsing, filtering, and summarizing Windows event logs and generic log files.

## Use Cases

- Troubleshooting blue screens and crashes
- Tracking authentication failures
- Audit log review
- Application error analysis

## Installation

```bash
git clone https://github.com/S3nna13/log-parser-cli.git
cd log-parser-cli
pip install -r requirements.txt
```

## Usage

```bash
# Parse and display as table
python -m logparser ./logs/system.evtx

# Filter by error level
python -m logparser ./logs/system.evtx --level error,critical

# Filter by event ID
python -m logparser ./logs/system.evtx --event-id 1001,2002

# Search by keyword
python -m logparser ./logs/app.log --keyword "disk full"

# Date range filter
python -m logparser ./logs/system.evtx --since 7d --until 2026-01-20

# Summary statistics
python -m logparser ./logs/system.evtx --summary

# Export to HTML
python -m logparser ./logs/system.evtx --format html --output report.html

# Export to CSV
python -m logparser ./logs/system.evtx --format csv --output events.csv

# Limit output
python -m logparser ./logs/system.evtx --top 100
```

## Supported Log Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| Windows Event Log | `.evtx` | Binary Windows event logs |
| CSV Export | `.csv` | Exported from Event Viewer |
| Text/Generic | `.log`, `.txt` | Syslog, IIS, Apache, app logs |

## Filter Examples

```bash
# Combine multiple filters
python -m logparser ./logs/system.evtx --level error --since 7d --keyword "disk"

# Filter by source
python -m logparser ./logs/system.evtx --source "Service Control Manager"
```

## License

MIT License — see [LICENSE](LICENSE)
