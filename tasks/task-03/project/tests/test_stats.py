"""Tests for tradestats. Run with: pytest -q tests"""
from datetime import datetime
from pathlib import Path

import pytest

from tradestats.loader import load_trades
from tradestats.pnl import trade_pnl
from tradestats.report import summary
from tradestats.stats import equity_curve, max_drawdown, win_rate

DATA = Path(__file__).resolve().parent.parent / "data" / "trades.csv"


def test_equity_curve_starts_at_balance():
    assert equity_curve([100.0, -50.0], start=1_000.0) == [1_000.0, 1_100.0, 1_050.0]


def test_long_and_short_pnl():
    trades = load_trades(DATA)
    by_id = {t.trade_id: t for t in trades}
    assert trade_pnl(by_id["T01"]) == pytest.approx(446.0)   # long, +45 pips, 1 lot
    assert trade_pnl(by_id["T02"]) == pytest.approx(-304.0)  # short, price rose 30 pips


def test_trades_in_exit_order():
    exits = [t.exit_time for t in load_trades(DATA)]
    assert exits == sorted(exits)
    assert exits[0] == datetime(2025, 2, 3, 15, 0)


def test_max_drawdown_simple():
    assert max_drawdown([100.0, 120.0, 90.0, 110.0]) == pytest.approx(-0.25)


def test_win_rate():
    assert win_rate([10.0, -5.0, 3.0, 0.0]) == pytest.approx(0.5)


def test_summary():
    s = summary(DATA)
    assert s["trades"] == 10
    assert s["net_pnl"] == pytest.approx(202.0)
    assert s["return_pct"] == pytest.approx(2.02)
    assert s["max_drawdown"] == pytest.approx(-0.1109)
