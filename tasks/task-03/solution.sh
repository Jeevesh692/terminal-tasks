#!/usr/bin/env bash
# solution.sh: reference solution for task-03. Fixes the two root causes in /task/tradestats.
set -euo pipefail

# Bug 1, loader.py: exit times were sorted as day-first text, so 10/02 came after 03/03.
# Sort by the parsed datetime instead.
sed -i 's/rows.sort(key=lambda row: row\["exit_time"\])/rows.sort(key=lambda row: datetime.strptime(row["exit_time"], TIME_FORMAT))/' /task/tradestats/loader.py

# Bug 2, stats.py: curve=[] is a mutable default, so balances piled up across calls.
# Drop the default and start a new list on every call.
sed -i 's/def equity_curve(pnls, start=10_000.0, curve=\[\]):/def equity_curve(pnls, start=10_000.0):/' /task/tradestats/stats.py
sed -i 's/^    balance = start$/    balance = start\n    curve = []/' /task/tradestats/stats.py
