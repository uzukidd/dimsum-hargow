#!/usr/bin/env python3
"""Parse events JSON and print to console. Optional: filter by time range, add event."""

import argparse
import json
import locale
import os
import uuid
from datetime import datetime

DEFAULT_DATA = {"timezone": "Asia/Shanghai", "events": []}


def parse_dt(s):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Invalid datetime: {s}")


def cmd_list(data, args):
    timezone = data.get("timezone", "N/A")
    events = data.get("events", [])

    if args.from_ is not None and args.to_ is not None:
        q_from = parse_dt(args.from_)
        q_to = parse_dt(args.to_)
        filtered = []
        for e in events:
            try:
                e_from = parse_dt(e.get("from", ""))
                e_to = parse_dt(e.get("to", ""))
                if e_from <= q_to and e_to >= q_from:
                    filtered.append(e)
            except ValueError:
                continue
        events = filtered
        print(f"Query range: {args.from_} ~ {args.to_}")
        print(f"Timezone: {timezone}\n")
        print(f"Events in range ({len(events)}):\n")
    else:
        print(f"Timezone: {timezone}\n")
        print(f"Events ({len(events)}):\n")

    for i, e in enumerate(events, 1):
        print(f"--- Event {i} ---")
        print(f"  UUID: {e.get('uuid', '')}")
        print(f"  Name: {e.get('name', '')}")
        print(f"  From: {e.get('from', '')}")
        print(f"  To:   {e.get('to', '')}")
        print(f"  Desc: {e.get('desc', '')}")
        print()


def cmd_add(data, args):
    event_id = args.uuid or str(uuid.uuid4())
    parse_dt(args.from_)
    parse_dt(args.to_)
    event = {
        "uuid": event_id,
        "name": args.name,
        "from": args.from_,
        "to": args.to_,
        "desc": args.desc or "",
    }
    events = data.get("events", [])
    events.append(event)
    data["events"] = events
    enc = args.encoding
    with open(args.json_file, "w", encoding=enc) as f:
        json.dump(data, f, ensure_ascii=(enc.lower() == "ascii"), indent=2)
    print(f"Added event: {args.name} (uuid: {event_id})")


def cmd_remove(data, args):
    events = data.get("events", [])
    before = len(events)
    events = [e for e in events if e.get("uuid") != args.uuid]
    if len(events) == before:
        print(f"Event not found: {args.uuid}")
        return
    data["events"] = events
    enc = args.encoding
    with open(args.json_file, "w", encoding=enc) as f:
        json.dump(data, f, ensure_ascii=(enc.lower() == "ascii"), indent=2)
    print(f"Removed event: {args.uuid}")


def main():
    p = argparse.ArgumentParser(description="Events JSON: list or add events.")
    p.add_argument("--file", "-f", dest="json_file", default="events.json", help="Path to JSON file")
    p.add_argument("--encoding", "-e", default=locale.getpreferredencoding(), help="File encoding (default: system default, e.g. cp936 on Chinese Windows)")
    p.add_argument("--from", dest="from_", metavar="FROM", help="Query range start")
    p.add_argument("--to", dest="to_", metavar="TO", help="Query range end")
    p.add_argument("--today", action="store_true", help="Query events for today (ignored if --from/--to given)")
    p.set_defaults(cmd="query")
    sub = p.add_subparsers(dest="cmd", help="query (default), add, or remove")

    query_p = sub.add_parser("query", help="Query events, optionally filter by time range")
    query_p.add_argument("--from", dest="from_", metavar="FROM", help="Query range start")
    query_p.add_argument("--to", dest="to_", metavar="TO", help="Query range end")
    query_p.add_argument("--today", action="store_true", help="Query events for today (ignored if --from/--to given)")

    add_p = sub.add_parser("add", help="Add a new event")
    add_p.add_argument("--name", required=True, help="Event name")
    add_p.add_argument("--from", dest="from_", required=True, metavar="FROM", help="Start time (e.g. 2025-01-01 00:00:00)")
    add_p.add_argument("--to", dest="to_", required=True, metavar="TO", help="End time")
    add_p.add_argument("--desc", default="", help="Description")
    add_p.add_argument("--uuid", help="UUID (default: auto-generated)")

    remove_p = sub.add_parser("remove", help="Remove event by UUID")
    remove_p.add_argument("--uuid", required=True, help="UUID of event to remove")

    args = p.parse_args()
    if args.cmd is None:
        args.cmd = "query"

    if args.cmd == "query" and getattr(args, "today", False) and args.from_ is None and args.to_ is None:
        today = datetime.now().strftime("%Y-%m-%d")
        args.from_ = f"{today} 00:00:00"
        args.to_ = f"{today} 23:59:59"

    enc = args.encoding
    if os.path.isfile(args.json_file):
        with open(args.json_file, encoding=enc) as f:
            data = json.load(f)
    else:
        data = dict(DEFAULT_DATA)
        with open(args.json_file, "w", encoding=enc) as f:
            json.dump(data, f, ensure_ascii=(enc.lower() == "ascii"), indent=2)

    if args.cmd == "add":
        cmd_add(data, args)
    elif args.cmd == "remove":
        cmd_remove(data, args)
    else:
        cmd_list(data, args)


if __name__ == "__main__":
    main()
