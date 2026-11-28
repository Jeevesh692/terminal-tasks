#!/usr/bin/env bash
# solution.sh: reference solution for task-02. Reads /task/broker_a.csv and /task/broker_b.csv, writes /task/daily_pnl.csv.
set -euo pipefail

# Input and output paths. Override with IN_A=... IN_B=... OUT=... to test outside the container.
IN_A="${IN_A:-/task/broker_a.csv}"
IN_B="${IN_B:-/task/broker_b.csv}"
OUT="${OUT:-/task/daily_pnl.csv}"

# Python does the work: per-broker dedupe by trade_id, local time -> New York time -> forex trading date
# (17:00 New York close), exact decimal sums, halves rounded away from zero, two decimals, sorted by date.
python3 - "$IN_A" "$IN_B" "$OUT" <<'PY'
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

in_a, in_b, out = sys.argv[1:4]
new_york = ZoneInfo("America/New_York")
totals = defaultdict(Decimal)

for path, tz_name in ((in_a, "America/New_York"), (in_b, "Europe/Berlin")):
    zone = ZoneInfo(tz_name)
    seen = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip the header
        for row in reader:
            if not row or not row[0].strip():
                continue
            trade_id, ts, _symbol, pnl = (cell.strip() for cell in row[:4])
            if trade_id in seen:
                continue
            seen.add(trade_id)
            local = datetime.strptime(ts, "%Y-%m-%d %H:%M").replace(tzinfo=zone)
            ny = local.astimezone(new_york)
            trading_date = ny.date() + timedelta(days=1) if ny.hour >= 17 else ny.date()
            totals[trading_date.isoformat()] += Decimal(pnl)

with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("date,pnl\n")
    for day in sorted(totals):
        value = totals[day].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        f.write(f"{day},{value}\n")
PY

exit 0
