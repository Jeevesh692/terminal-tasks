"""Load closed trades from a broker CSV export."""
import csv
from dataclasses import dataclass
from datetime import datetime

# The broker writes day-first dates, e.g. 07/03/2025 14:30 is 7 March 2025.
TIME_FORMAT = "%d/%m/%Y %H:%M"


@dataclass
class Trade:
    trade_id: str
    entry_time: datetime
    exit_time: datetime
    side: str
    lots: float
    entry_price: float
    exit_price: float


def _parse_row(row):
    """Turn one CSV row into a Trade."""
    return Trade(
        trade_id=row["trade_id"],
        entry_time=datetime.strptime(row["entry_time"], TIME_FORMAT),
        exit_time=datetime.strptime(row["exit_time"], TIME_FORMAT),
        side=row["side"].strip().lower(),
        lots=float(row["lots"]),
        entry_price=float(row["entry_price"]),
        exit_price=float(row["exit_price"]),
    )


def load_trades(path):
    """Return the trades in a CSV export, ordered by exit time, oldest first."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: row["exit_time"])
    return [_parse_row(row) for row in rows]
