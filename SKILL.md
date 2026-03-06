---
name: events-json
description: Manage events in the project's JSON store (query, add, remove, filter by time range). Use when editing events, adding/removing events, querying events by date, or when the user refers to events_template.json or parse_events.py.
---

# Events JSON

## Schema

- Root: `timezone` (string, e.g. `Asia/Shanghai`), `events` (array).
- Each event: `uuid`, `name`, `from`, `to`, `desc`. Datetime as `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`. UUID is auto-generated on add if omitted.

## CLI: parse_events.py

- `--file` / `-f`: JSON path (default: `events.json`). If the file does not exist, it is created with `{"timezone": "Asia/Shanghai", "events": []}`.
- `--encoding` / `-e`: File encoding for read/write (default: system default, e.g. `cp936` on Chinese Windows). Use `utf-8` for UTF-8; use `ascii` to escape non-ASCII in JSON.

| Command | Usage |
|--------|--------|
| **query** (default) | `python parse_events.py` or `python parse_events.py query`. Optional `--from` and `--to` to filter by time range; or use `--today` to query events for today (today 00:00:00–23:59:59). `--today` is ignored if `--from`/`--to` are given. |
| **add** | `python parse_events.py add --name "..." --from "..." --to "..."` with optional `--desc`, `--uuid`. |
| **remove** | `python parse_events.py remove --uuid "..."` |

## Batch / shell scripts (scripts/)

Run from project root.

| Script | Windows (.bat) | Linux/macOS (.sh) |
|--------|----------------|-------------------|
| **query today** | `scripts\query_today.bat` | `./scripts/query_today.sh` |
| **query range** | `scripts\query.bat "FROM" "TO"` | `./scripts/query.sh "FROM" "TO"` |
| **add** | `scripts\add.bat "NAME" "FROM" "TO" ["DESC"]` | `./scripts/add.sh "NAME" "FROM" "TO" ["DESC"]` |
| **remove** | `scripts\remove.bat "UUID"` | `./scripts/remove.sh "UUID"` |

(.sh may need `chmod +x scripts/*.sh` once.)

## Time range filter

Query only events that overlap `[--from, --to]`: keep event when `event.from <= query_to` and `event.to >= query_from`.

## When modifying JSON by hand

- Preserve `timezone` and `events` structure.
- Each event must have `uuid`, `name`, `from`, `to`, `desc`.
- Use consistent datetime format so the script’s `parse_dt()` (supports date or datetime) works.
