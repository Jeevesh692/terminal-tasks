"""Summarise a broker export in one call."""
from tradestats.loader import load_trades
from tradestats.pnl import trade_pnl
from tradestats.stats import equity_curve, max_drawdown, win_rate


def summary(path, start=10_000.0):
    """Return the headline numbers for the trades in a CSV export."""
    trades = load_trades(path)
    pnls = [trade_pnl(trade) for trade in trades]
    curve = equity_curve(pnls, start)
    return {
        "trades": len(trades),
        "net_pnl": round(sum(pnls), 2),
        "final_balance": round(curve[-1], 2),
        "return_pct": round((curve[-1] / curve[0] - 1) * 100, 2),
        "max_drawdown": round(max_drawdown(curve), 4),
        "win_rate": round(win_rate(pnls), 4),
    }
