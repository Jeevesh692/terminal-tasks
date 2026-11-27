# Clean a broker price export

`/task/prices.csv` is an hourly EURUSD export from a broker. Write a cleaned copy to `/task/clean.csv` that has:
- exactly one header row: `time,open,high,low,close`
- Unix (LF) line endings
- no bad rows: a bad row has more or fewer than 5 fields, or an empty field
- rows sorted by time, oldest first

Do not modify `/task/prices.csv`.