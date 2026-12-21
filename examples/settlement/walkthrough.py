"""A four-trade historical exercise. This calendar covers one week in May 2024."""
from datetime import date, timedelta

HOLIDAY = date(2024, 5, 27)
TRANSITION = date(2024, 5, 28)
# Each expectation is explicit so the function under test cannot supply its own key.
EXPECTED = {
    date(2024, 5, 23): (2, date(2024, 5, 28)),
    date(2024, 5, 24): (2, date(2024, 5, 29)),
    date(2024, 5, 28): (1, date(2024, 5, 29)),
    date(2024, 5, 29): (1, date(2024, 5, 30)),
}


def standard_path(trade: date) -> tuple[date, ...]:
    """Return the counted business days for a fixture trade, including the due day."""
    if trade not in EXPECTED:
        raise ValueError("Use one of the four May 2024 example trades only")
    lag = 2 if trade < TRANSITION else 1
    days = []
    current = trade
    while len(days) < lag:
        current += timedelta(days=1)
        if current.weekday() < 5 and current != HOLIDAY:
            days.append(current)
    return tuple(days)


def main() -> None:
    print("Trade       Cycle  Counted business days    Due")
    for trade, (lag, due) in EXPECTED.items():
        days = standard_path(trade)
        if (len(days), days[-1]) != (lag, due):
            raise ValueError(f"Unexpected path for {trade}: {days}")
        counted = ", ".join(day.isoformat() for day in days)
        print(f"{trade}  T+{len(days)}    {counted:23}  {days[-1]}")

    # A deliberately broken shortcut returns one fixed date for every trade.
    constant = date(2024, 5, 29)
    matches = [trade for trade, (_, due) in EXPECTED.items() if due == constant]
    central_pair = [date(2024, 5, 24), date(2024, 5, 28)]
    if matches != central_pair:
        raise ValueError("Check the dates used for the constant-output counterexample")
    print("\nAlways returning May 29 passes 2/2 middle rows and only 2/4 overall.")


if __name__ == "__main__":
    main()
