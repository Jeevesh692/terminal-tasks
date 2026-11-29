"""Profit and loss of a single trade, in account currency (USD)."""

CONTRACT_SIZE = 100_000   # units in one standard lot
COMMISSION_PER_LOT = 4.0  # USD charged per lot, per trade


def trade_pnl(trade):
    """Return the net P&L of a closed trade: price move times size, minus commission."""
    direction = 1 if trade.side == "long" else -1
    gross = (trade.exit_price - trade.entry_price) * direction * trade.lots * CONTRACT_SIZE
    return gross - COMMISSION_PER_LOT * trade.lots
