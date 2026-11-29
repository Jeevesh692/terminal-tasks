"""Statistics over a sequence of trade P&Ls."""


def equity_curve(pnls, start=10_000.0, curve=[]):
    """Return the account balance before the first trade and after each trade."""
    balance = start
    curve.append(balance)
    for pnl in pnls:
        balance += pnl
        curve.append(balance)
    return curve


def max_drawdown(curve):
    """Return the largest fall from a running peak, as a negative fraction (-0.1 = a 10% fall)."""
    peak = curve[0]
    worst = 0.0
    for value in curve:
        peak = max(peak, value)
        worst = min(worst, (value - peak) / peak)
    return worst


def win_rate(pnls):
    """Return the fraction of trades with a positive P&L."""
    if not pnls:
        return 0.0
    return sum(1 for pnl in pnls if pnl > 0) / len(pnls)
