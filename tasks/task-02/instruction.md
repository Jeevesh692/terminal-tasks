# Daily P&L per forex trading day from two brokers

Two broker trade logs are in `/task`:
- `/task/broker_a.csv`: times are New York local time (`America/New_York`)
- `/task/broker_b.csv`: times are Berlin local time (`Europe/Berlin`)

Both have the columns `trade_id,time,symbol,pnl`, with `time` written as `YYYY-MM-DD HH:MM`. When a broker re-sends a trade, the same row can appear more than once in its file: count each `trade_id` only once.

Group the trades by forex trading day. A trading day closes at 17:00 New York time: a trade at or after 17:00 New York time belongs to the next calendar date, and a trade before 17:00 belongs to its New York calendar date. That date is the trade's trading date.

Write `/task/daily_pnl.csv` with the total P&L of both brokers for each trading date:
- header: `date,pnl`
- `date` is the trading date as `YYYY-MM-DD`; include only dates that have at least one trade
- `pnl` is that date's exact sum, rounded to two decimals with halves rounded away from zero, and always written with exactly two decimals (for example `12.50`)
- rows sorted by date, oldest first
- Unix (LF) line endings

Do not modify the input files.
