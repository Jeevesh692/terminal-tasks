# Fix the tradestats test suite

`/task` holds `tradestats`, a small Python library that summarises closed forex trades. Its tests are in `/task/tests`, and some of them fail. Run them with:

    cd /task && pytest -q tests

Fix the library code in `/task/tradestats` so that the whole suite passes.
- Do not edit anything in `/task/tests` or `/task/data`.
- Fix the root causes. Hidden checks test the library on other inputs, so a change that only makes these particular tests pass will fail them.
