"""Windows .evtx binary log parser."""

import datetime
from pathlib import Path
from typing import Any

from Evtx.Evtx import Evtx
from Evtx.Views import evtx_file_xml_view


def _parse_level(level: int) -> str:
    mapping = {0: "Information", 1: "Critical", 2: "Error", 3: "Warning", 4: "Information"}
    return mapping.get(level, "Information")


class EVTXParser:
    """Parser for Windows Event Log (.evtx) files."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        """Parse an .evtx file and return a list of EventRecord dicts."""
        events = []
        path = Path(filepath)
        if not path.exists():
            print(f"Warning: File not found: {filepath}")
            return events
        try:
            with Evtx(str(path)) as log:
                for record in log.records():
                    try:
                        xml = record.xml()
                        import xml.etree.ElementTree as ET

                        root = ET.fromstring(xml)
                        ns = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
                        system = root.find("e:System", ns)
                        if system is None:
                            continue
                        event_id = system.findtext("e:EventID", default="0", namespaces=ns)
                        level = int(system.findtext("e:Level", default="4", namespaces=ns))
                        source = system.findtext("e:Provider", default="", namespaces=ns)
                        time_str = system.findtext("e:TimeCreated", default="", namespaces=ns)
                        computer = system.findtext("e:Computer", default="", namespaces=ns)
                        # Extract message from rendering info or data
                        data_elem = root.find("e:EventData", ns)
                        message = ""
                        if data_elem is not None:
                            data_items = [d.text or "" for d in data_elem.findall("e:Data", ns)]
                            message = " | ".join(data_items)
                        events.append({
                            "timestamp": datetime.datetime.fromisoformat(time_str.replace("Z", "+00:00")) if time_str else None,
                            "event_id": int(event_id),
                            "level": _parse_level(level),
                            "source": source,
                            "message": message,
                            "computer": computer,
                            "user": "",
                        })
                    except Exception as e:
                        print(f"Warning: Skipped malformed record: {e}")
                        continue
        except Exception as e:
            print(f"Error parsing EVTX: {e}")
        return events
