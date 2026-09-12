"""Validate a development log and render review work for an explicit date. Python 3.10+."""
import argparse
import csv
import html
from datetime import date
from pathlib import Path
import re
import sys
from urllib.parse import quote, urlsplit

FIELDS = ("record_id", "event_date", "institution", "development", "event_type", "event_status", "summary", "source_url", "source_pinpoint", "reviewed_on", "workflow_status", "owner", "next_review_date", "review_question")
OPTIONAL = {"owner", "next_review_date"}
STATUSES = ("unassessed", "in_review", "action_required", "implemented", "monitoring", "archived")


def iso(value, label):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{label} must use YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{label} is not a calendar date") from None


def read_records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)) or set(reader.fieldnames) != set(FIELDS):
            raise ValueError("CSV header must contain each documented column exactly once")
        rows, ids = [], set()
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"row {line}: field count does not match header")
            row = {key: value.strip() for key, value in row.items()}
            for key in set(FIELDS) - OPTIONAL:
                if not row[key]:
                    raise ValueError(f"row {line}: {key} is required")
            ident = row["record_id"]
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident) or ident in ids:
                raise ValueError(f"row {line}: record_id must be a unique lowercase slug")
            ids.add(ident)
            event = iso(row["event_date"], f"row {line}: event_date")
            review = iso(row["reviewed_on"], f"row {line}: reviewed_on")
            if review < event:
                raise ValueError(f"row {line}: review predates the event")
            if row["next_review_date"] and iso(row["next_review_date"], f"row {line}: next_review_date") < review:
                raise ValueError(f"row {line}: next review predates recorded review")
            if row["workflow_status"] not in STATUSES:
                raise ValueError(f"row {line}: unsupported workflow_status")
            if row["workflow_status"] in ("in_review", "action_required", "implemented", "monitoring") and not row["owner"]:
                raise ValueError(f"row {line}: {row['workflow_status']} needs an owner")
            if row["event_type"] not in ("case_decision", "rule", "proposed_rule", "guidance", "order"):
                raise ValueError(f"row {line}: unsupported event_type")
            if row["event_status"] not in ("issued", "proposed", "final", "interim"):
                raise ValueError(f"row {line}: unsupported event_status")
            url = urlsplit(row["source_url"])
            if url.scheme != "https" or not url.hostname or not url.hostname.endswith(".gov") or url.username or url.password or url.port or any(c.isspace() for c in row["source_url"]):
                raise ValueError(f"row {line}: source_url must be an HTTPS government source without credentials or a port")
            rows.append(row)
    if not rows:
        raise ValueError("CSV must contain at least one development")
    return sorted(rows, key=lambda row: (row["event_date"], row["record_id"]), reverse=True)


def attention(row, as_of, stale_days):
    if row["workflow_status"] == "archived":
        return "Archived"
    flags = []
    if not row["owner"]:
        flags.append("Assign owner")
    if not row["next_review_date"]:
        flags.append("Schedule review")
    elif date.fromisoformat(row["next_review_date"]) <= as_of:
        flags.append("Review due")
    if (as_of - date.fromisoformat(row["reviewed_on"])).days > stale_days:
        flags.append("Refresh source")
    return "; ".join(flags) or "Scheduled"


def cell(value):
    return html.escape(value, quote=False).replace("|", "&#124;").replace("\r", "").replace("\n", "<br>")


def render(rows, as_of, stale_days):
    if any(date.fromisoformat(row["event_date"]) > as_of or date.fromisoformat(row["reviewed_on"]) > as_of for row in rows):
        raise ValueError("as-of date precedes an event or source review in this file")
    lines = ["# Financial regulatory development review", "", f"As of {as_of.isoformat()}. Records: {len(rows)}. Source refresh threshold: more than {stale_days} days since review.", "", "Workflow status records an organization's assessment work. It does not determine whether a legal authority is effective. Unassigned sample records have no adopted compliance deadline.", "", "| Date and development | Institution / event status | Summary | Review question | Workflow / owner | Attention | Primary source |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        values = [f'{row["event_date"]}\n{row["development"]}', f'{row["institution"]}\n{row["event_type"]}: {row["event_status"]}', row["summary"], row["review_question"], f'{row["workflow_status"]}\n{row["owner"] or "Unassigned"}', attention(row, as_of, stale_days)]
        url = quote(row["source_url"], safe=":/?#=&%.-_~+")
        source = f'[Primary source]({url}) — {cell(row["source_pinpoint"])}; reviewed {row["reviewed_on"]}'
        lines.append("| " + " | ".join([*(cell(value) for value in values), source]) + " |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "render"))
    parser.add_argument("csv", type=Path)
    parser.add_argument("--as-of", help="Required for render; YYYY-MM-DD")
    parser.add_argument("--stale-after-days", type=int, default=90, help="Internal source-review interval; default 90, not a legal deadline")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.stale_after_days < 0:
            raise ValueError("stale-after-days must be nonnegative")
        rows = read_records(args.csv)
        if args.command == "validate":
            if args.output or args.as_of:
                parser.error("--output and --as-of are for render")
            print(f"Valid: {len(rows)} development records")
            return 0
        if not args.as_of:
            parser.error("render requires --as-of")
        report = render(rows, iso(args.as_of, "as-of"), args.stale_after_days)
        if args.output:
            if args.output.resolve() == args.csv.resolve():
                raise ValueError("report path must differ from the input CSV")
            if args.output.exists() and not args.force:
                raise ValueError("report already exists; use --force to replace it")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report, encoding="utf-8")
            print(f"Wrote {len(rows)} developments to {args.output}")
        else:
            print(report, end="")
        return 0
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
