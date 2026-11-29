"""Checks for task-03: the tradestats suite passes because the root causes in the library are fixed."""
import hashlib
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, "/task")

TASK = Path("/task")
# sha256sum of the original files, so an agent can't pass by editing the tests or the data.
VISIBLE_TESTS_SHA256 = "5260a734db1a1f5d0ccc7e16fa313d23138b212817d41e92b5c5b921c00b2e2f"
DATA_SHA256 = "8a7ed69e0fab73238632f128fbf73e88522c890b7956ca4ebd92ca3659994398"


def sha256(path):
    """Return the hex sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_visible_tests_unchanged():
    """/task/tests/test_stats.py is byte-for-byte the original."""
    assert sha256(TASK / "tests" / "test_stats.py") == VISIBLE_TESTS_SHA256


def test_data_unchanged():
    """/task/data/trades.csv is byte-for-byte the original."""
    assert sha256(TASK / "data" / "trades.csv") == DATA_SHA256


def test_visible_suite_passes():
    """The whole visible suite passes when run the way the instruction says."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=TASK, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout[-2000:]


def test_equity_curve_is_fresh_on_every_call():
    """A second call to equity_curve does not carry over balances from the first."""
    from tradestats.stats import equity_curve
    equity_curve([5.0, 5.0], start=500.0)
    assert equity_curve([1.0], start=100.0) == [100.0, 101.0]


def test_trades_ordered_across_months_and_years(tmp_path):
    """load_trades orders by the real exit date, including across a month and a year."""
    from tradestats.loader import load_trades
    csv_file = tmp_path / "trades.csv"
    csv_file.write_text(
        "trade_id,entry_time,exit_time,side,lots,entry_price,exit_price\n"
        "X1,01/01/2026 09:00,02/01/2026 10:00,long,1,1.1000,1.1010\n"
        "X2,30/12/2025 09:00,31/12/2025 10:00,long,1,1.1000,1.1010\n"
        "X3,14/11/2025 09:00,15/12/2025 10:00,long,1,1.1000,1.1010\n"
    )
    assert [t.trade_id for t in load_trades(csv_file)] == ["X3", "X2", "X1"]


def test_dates_still_read_day_first(tmp_path):
    """05/03/2025 is still read as 5 March, not 3 May."""
    from tradestats.loader import load_trades
    csv_file = tmp_path / "trades.csv"
    csv_file.write_text(
        "trade_id,entry_time,exit_time,side,lots,entry_price,exit_price\n"
        "X1,05/03/2025 09:00,05/03/2025 10:00,long,1,1.1000,1.1010\n"
    )
    assert load_trades(csv_file)[0].exit_time == datetime(2025, 3, 5, 10, 0)


def test_summary_after_other_calls():
    """summary gives the right numbers even after equity_curve has been used elsewhere."""
    from tradestats.report import summary
    from tradestats.stats import equity_curve
    equity_curve([1.0], start=1.0)
    s = summary(TASK / "data" / "trades.csv")
    assert s == {"trades": 10, "net_pnl": 202.0, "final_balance": 10202.0,
                 "return_pct": 2.02, "max_drawdown": -0.1109, "win_rate": 0.5}
