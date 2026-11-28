# Daily P&L in UTC from two brokers

Two broker trade logs are in `/task`:
- `/task/broker_a.csv`: times are New York local time (`America/New_York`)
- `/task/broker_b.csv`: times are Berlin local time (`Europe/Berlin`)

Both have the columns `time,symbol,pnl`, with `time` written as `YYYY-MM-DD HH:MM`.

Write `/task/daily_pnl.csv` with the total P&L of both brokers for each UTC calendar day:
- header: `date,pnl`
- `date` is the UTC date as `YYYY-MM-DD`; include only days that have at least one trade
- `pnl` is that day's sum, written with exactly two decimals (for example `12.50`, `-3.00`)
- rows sorted by date, oldest first
- Unix (LF) line endings

Do not modify the input files.
