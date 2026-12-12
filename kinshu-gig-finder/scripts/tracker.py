#!/usr/bin/env python3
"""Store application drafts and reserve attempts before external actions."""

import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL UNIQUE,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    channel TEXT NOT NULL,
    destination TEXT NOT NULL,
    draft TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    note TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def canonical_url(value):
    url = urlsplit(value.strip())
    if url.scheme not in ("http", "https") or not url.hostname or url.username is not None:
        raise ValueError("Use a public HTTP or HTTPS listing URL.")
    tracking = {"fbclid", "gclid", "msclkid"}
    query = [
        (key, item)
        for key, item in parse_qsl(url.query, keep_blank_values=True)
        if not key.lower().startswith("utm_") and key.lower() not in tracking
    ]
    return urlunsplit((url.scheme, url.netloc.lower(), url.path or "/", urlencode(query), ""))


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("gigs.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    for field in ("source", "company", "role"):
        add.add_argument(field)
    add.add_argument("channel", choices=("form", "email", "whatsapp", "unknown"))
    add.add_argument("destination", nargs="?", default="")
    add.add_argument("--draft", default="")
    commands.add_parser("list")
    commands.add_parser("reserve").add_argument("id", type=int)
    resolve = commands.add_parser("resolve")
    resolve.add_argument("id", type=int)
    resolve.add_argument("status", choices=("sent", "blocked", "draft"))
    resolve.add_argument("note")
    commands.add_parser("export").add_argument("output", type=Path)
    return parser.parse_args()


def run(connection, args):
    if args.command == "add":
        source = canonical_url(args.source)
        connection.execute(
            """INSERT INTO leads (source, company, role, channel, destination, draft)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(source) DO UPDATE SET
                   company = excluded.company,
                   role = excluded.role,
                   channel = excluded.channel,
                   destination = excluded.destination,
                   draft = COALESCE(NULLIF(excluded.draft, ''), leads.draft),
                   updated_at = CURRENT_TIMESTAMP
               WHERE leads.status = 'draft'""",
            (source, args.company, args.role, args.channel, args.destination, args.draft),
        )
        record = connection.execute("SELECT * FROM leads WHERE source = ?", (source,)).fetchone()
        return dict(record)

    if args.command in ("reserve", "resolve"):
        if args.command == "reserve":
            status, note, allowed = "needs_check", "Reserved before sending.", ("draft", "draft")
            ready = "AND channel != 'unknown' AND trim(destination) != '' AND trim(draft) != ''"
        else:
            status, note = args.status, args.note.strip()
            if not note:
                raise ValueError("Record evidence or the reason for the status change.")
            allowed = ("needs_check", "blocked" if status == "draft" else "needs_check")
            ready = ""
        updated = connection.execute(
            f"""UPDATE leads SET status = ?, note = ?, updated_at = CURRENT_TIMESTAMP
               WHERE id = ? AND status IN (?, ?) {ready}""",
            (status, note, args.id, *allowed),
        )
        if updated.rowcount != 1:
            raise ValueError("Lead is missing, incomplete, or in a status that prevents this action.")
        return dict(connection.execute("SELECT * FROM leads WHERE id = ?", (args.id,)).fetchone())

    cursor = connection.execute("SELECT * FROM leads ORDER BY id")
    records = [dict(row) for row in cursor]
    if args.command == "list":
        return records

    fields = [column[0] for column in cursor.description]
    with args.output.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for record in records:
            writer.writerow({key: spreadsheet_value(value) for key, value in record.items()})
    return {"path": str(args.output), "rows": len(records)}


def spreadsheet_value(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    args = parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as connection:
            connection.row_factory = sqlite3.Row
            connection.execute(SCHEMA)
            with connection:
                result = run(connection, args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, sqlite3.Error) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
