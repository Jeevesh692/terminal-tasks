# Build log

Notes on how each task was built and what broke on the way. Mostly for me, so I remember why things are the way they are.

## task-01: clean a dirty broker CSV

The planted problems are Windows line endings, the header repeated halfway down, a row with an empty field and rows out of order. I wrote `expected.csv` by hand before writing the solution, so the test reference doesn't just copy whatever my script outputs.

What went wrong:

1. **solution.sh.** I had the cleaned-rows file at the start of a line, so bash tried to run it as a program and gave "Permission denied". Fixed by passing it to `sort` as an argument. Then `sort` was reading the raw input instead of the cleaned rows. Also `expected.csv` still had the 02:00 row that should have been dropped for its empty field, so I deleted it.
2. **Tests.** The fixtures were missing `.splitlines()`, a couple of names had typos, `test_sorted_by_time` had no assert at all (it passed on anything), and `test_prices_untouched` had its `not in` the wrong way round.
3. **Running it.** pytest said "no tests ran" because `test_outputs.py` was sitting in `task-01/` and not in `tests/`. That also broke the path to `expected.csv`. Inside the container `tests/` and `solution.sh` were missing, because a container only has what you put in it, so I mounted them with `-v`. `docker build` failed on an empty Dockerfile, so for the draft I used `python:3.12-slim` with mounts.

Lesson: my laptop, the repo and the container are three separate places. Check `pwd` and `ls` before assuming a file is there.

`.gitattributes` has `tasks/**/*.csv -text` so git never "fixes" the CRLF endings. Without it the task would lose its main trap on a fresh clone.

## run_task.sh and the template

Tests and `solution.sh` are never copied into the image. They're mounted only when grading, so an agent working in the container can't read the answers. The untouched check and the oracle run in two separate fresh containers, so the oracle can't pass because of something left over from the first run.

During the final check I found that `exit "$STATUS"` had ended up inside the `else` of the last `if`. If the untouched check wrongly passed but the oracle passed, the script still exited 0. Moved the exit to the end and checked all three cases with a fake `docker` that returns whatever exit code I give it.

## task-02: daily P&L per forex trading day

First version: two broker logs in New York and Berlin time, daily P&L across the March DST changes. Every model solved it straight away. The traps were all in the instruction, so a careful reader just follows them.

Second round I added re-sent duplicate trades and totals that land exactly on half a cent (`printf "%.2f"` rounds 5.245 to 5.24, so floats or printf get it wrong). Then I switched the day boundary to the forex trading day, which closes at 17:00 New York time, and added a Sunday-evening trade.

Result: still solved by every model I tried (Opus, Sonnet 4.6, Haiku 5.5), 11/11 checks each. Haiku made a dedupe bug and caught it with its own check. Sonnet took about 5x longer. To make sure the checks themselves are good, I ran them against four wrong solutions (midnight UTC cutoff, fixed 22:00 UTC cutoff, float rounding, no dedupe) and each one fails.

Lesson: a well-specified data task is easy for current models even with traps in it. Silent traps like duplicates and rounding are the best kind, because nothing throws an error, but the instruction still has to describe them, and once it does the model handles them.

## task-03: debug tradestats

So task-03 is a debugging task instead. The agent gets `tradestats`, a small library of about 100 lines with 6 visible tests, 2 of them failing, and has to fix the library without touching the tests or the data.

There are two root causes:

- `loader.py` sorts exit times as text. The dates are day-first (`10/02/2025`), so text order isn't date order and February trades land after March ones.
- `stats.equity_curve` has `curve=[]` as a default argument. Python creates that list once, so balances pile up across calls. `test_summary` fails with one number in the full suite and a different one when run alone with `-k test_summary`, which is the clue.

The obvious shortcut is to patch `report.py` (for example divide by `start` instead of `curve[0]`) and fix only the sort. That makes all 6 visible tests pass. The hidden checks hash the visible tests and the data, then test `equity_curve` and `load_trades` directly on new inputs (across a month and a year end, and a date that only works day-first), so that shortcut still fails 2 of 7.

Checked before committing:

| Version of the code | Hidden checks |
|---|---|
| untouched | 3/7 pass |
| reference `solution.sh` | 7/7 pass |
| only `report.py` patched + sort fixed | 5/7 pass |
| only the mutable default fixed | 4/7 pass |

Agent runs: one fresh session each for Opus, Sonnet and Haiku, given only the task folder and the instruction. All three found both bugs and passed 7/7, in 9 to 27 seconds. Haiku took 14 tool calls, the other two 3 or 4. None of them tried the `report.py` shortcut. All three also passed task-01 (7/7).

So task-03 isn't hard either. Textbook bugs get recognised on sight. The next version needs a bug that only shows up from the data: something like a rolling window that's off by one bar, or a cost charged once per trade instead of per lot, where the code looks fine and you have to work out the right number by hand to see it's wrong.
