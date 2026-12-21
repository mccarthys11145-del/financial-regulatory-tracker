# Financial regulatory tracker

Keep a dated record of selected legal developments, a primary source, and a concrete organizational review question. `tracker.py` validates the CSV and renders a Markdown review table showing unassigned work, missing review dates, due reviews, and sources that need refreshing.

## Run

Requires Python 3.10 or later and no external packages. In this directory:

```text
python tracker.py validate developments.csv
python tracker.py render developments.csv --as-of 2026-09-12
python tracker.py render developments.csv --as-of 2026-09-12 --stale-after-days 60 --output review.md
python -m unittest discover -s tests -v
```

The reporting date is mandatory. Use the actual review date when generating a later report. A report cannot predate any event or source review in the input. `--stale-after-days` sets an internal source-review interval, not a statutory deadline. Its default is 90 days; a source becomes due for refresh only after that many days have elapsed. A scheduled review is due on its specified date.

Use `--force` to replace an existing report. An output path cannot replace the input CSV. Exit code `0` means success and `2` means an input or output error. Reports and command output use UTF-8. The tool runs locally without network calls, notifications, or automated legal-status changes. See the generated [sample review](sample-review.md).

## A worked example

[Two trades, one settlement date](examples/settlement) reconstructs the May 2024 move to T+1. Use the four fictional trades to see how a program can pass two checks without counting a single business day. The example has its own one-row CSV and does not change the five-record sample.

## Sample scope

The five records are selected historical developments whose primary materials were reviewed on September 12, 2026: the 2024 *CFPB v. CFSA*, *Jarkesy*, and *Loper Bright* decisions; the 2026 *Slaughter* decision; and the 2026 *Cook* interim order. The collection is not a complete regulatory feed.

`final` describes a final merits decision in the source record. `interim` identifies the *Cook* stay ruling; it is not a final determination of every question about Federal Reserve independence. Neither value certifies that all related proceedings are finished.

All organizational workflow statuses begin as `unassessed`; owners and next-review dates are blank. No actual organization's compliance determination or deadline is represented. The review questions are editorial prompts for applying the authorities.

## CSV fields

Preserve each header exactly once; column order may change. Use UTF-8 CSV, with standard quoting for fields containing commas, line breaks, or quotation marks. UTF-8 BOM files are supported. Import identifiers and dates as text when editing in a spreadsheet so date strings remain `YYYY-MM-DD`.

| Field | Rule |
| --- | --- |
| `record_id` | Unique lowercase slug containing letters, digits, or hyphens |
| `event_date` | Date of the development in `YYYY-MM-DD` |
| `institution` | Relevant agency, court, or other institution |
| `development` | Short identifiable title |
| `event_type` | `case_decision`, `rule`, `proposed_rule`, `guidance`, or `order` |
| `event_status` | `issued`, `proposed`, `final`, or `interim` |
| `summary` | Narrow statement of what the cited material establishes |
| `source_url` | HTTPS government source without credentials or a custom port |
| `source_pinpoint` | Page, section, or disposition supporting the statement |
| `reviewed_on` | Source review date, on or after the event |
| `workflow_status` | `unassessed`, `in_review`, `action_required`, `implemented`, `monitoring`, or `archived` |
| `owner` | Organization's responsible person or role; required for active work statuses |
| `next_review_date` | Optional internal review date; cannot predate `reviewed_on` |
| `review_question` | Applicability or control question to resolve |

`owner` and `next_review_date` are the only optional fields. An unassessed record may be unassigned. `in_review`, `action_required`, `implemented`, and `monitoring` require an owner. Archived records are excluded from attention flags. A missing owner and a missing review date remain separately visible, even if one has been completed.

## Update process

1. Open the primary source and record its actual event date and precise procedural status. Verify later orders or amendments where they affect the summary.
2. Record the holding or change in `summary`; put the organization's question in `review_question`.
3. Assign an owner and determine applicability. Record supporting work in the organization's own review log.
4. Set a review date appropriate to the issue. Keep legally mandated dates in the underlying source and the organization's obligations register; this sample does not calculate them.
5. Revalidate, generate a new dated report, and retain the earlier assessment history.

The validator checks form and internal consistency; it does not open links, infer legal effective dates, provide automatic monitoring, or determine whether a rule applies to a particular business.

## Tests

Tests invoke the CLI in separate processes. They cover valid rendering, duplicate and malformed records, invalid calendar dates, invalid workflow status, active work without an owner, stale sources, due-review boundaries, separate missing prerequisites, archived records, escaped text, and input-file protection.

## License

The original code, editorial dataset, and documentation are available under the [MIT License](LICENSE), copyright (c) 2026 Stephen McCarthy. Referenced opinions and other third-party source materials retain their respective terms or public-domain status. The MIT License does not change the status of those source materials.
