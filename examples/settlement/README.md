# Two trades, one settlement date

**Stephen McCarthy · Historical example · December 21, 2026**

Imagine a reviewer sees two U.S. equity trade records. Both show May 29, 2024 as the scheduled settlement date. Someone suspects a copy error. The useful evidence is in the paths to Wednesday.

Assume ordinary trades on the standard U.S. cycle, with no exception, alternate agreement, delay or failure. All four trades are synthetic. The historical calendar is real.

| Trade in May 2024 | Cycle | Business days counted after trade | Scheduled settlement |
| --- | --- | --- | --- |
| Thursday 23 | T+2 | Friday 24, Tuesday 28 | Tuesday 28 |
| Friday 24 | T+2 | Tuesday 28, Wednesday 29 | Wednesday 29 |
| Tuesday 28 | T+1 | Wednesday 29 | Wednesday 29 |
| Wednesday 29 | T+1 | Thursday 30 | Thursday 30 |

The market observed Memorial Day on Monday, May 27. T is the trade date. The next business day counts as day one. The cycle in this example follows the trade date, even when settlement falls after the change.

## Try to make a weak check pass

Imagine a program that always returns Wednesday, May 29. If the test checks only the due dates on the middle two rows, the program scores 2/2. The adjacent dates bring the same program down to 2/4. Require the counted days as evidence and a fixed date alone can never supply a complete answer.

Run these commands from the repository root with Python 3.10 or later. The example uses only the standard library.

```text
python tracker.py validate examples/settlement/settlement.csv
python tracker.py render examples/settlement/settlement.csv --as-of 2026-12-21
python examples/settlement/walkthrough.py
python -m unittest discover -s tests -v
```

The CSV records the adoption date under `event_date`. The summary identifies the effective date and the separate compliance date. The internal review date stays blank. The tracker validates the shape of the record. The walkthrough tests the calendar reasoning independently.

## What belongs in a review file

Save the provision, the date it applies to the example, the trade timestamp, the calendar used, each business day counted, and the expected result. If the question concerns what actually settled, look for confirmation in the settlement records. These examples establish only scheduled dates.

## Sources and limits

- The [SEC release page](https://www.sec.gov/rule-release/34-96930) identifies February 15, 2023 as the issuance date. The [adopting release](https://www.sec.gov/files/rules/final/2023/34-96930.pdf) covers timing in Part VII.A and the scope of Rule 15c6-1(a).
- The [SEC staff guide](https://www.sec.gov/investment/settlement-cycle-small-entity-compliance-guide-15c6-1-15c6-2-204-2) explains the May 5, 2023 effective date and May 28, 2024 compliance date.
- The [DTC conversion calendar](https://www.dtcc.com/-/media/Files/PDFs/T2/T1-Conversion-Weekend-Statement.pdf) identifies the holiday and the cutover. [DTCC’s transition overview](https://www.dtcc.com/insights/2023/accelerating-to-t-1-a-global-custodians-perspective) describes May 29 as a double settlement day.

The walkthrough refuses inputs outside the four example dates. It cannot determine a real transaction’s settlement date or whether a firm complied with a rule. Prepared with AI assistance for educational use.
