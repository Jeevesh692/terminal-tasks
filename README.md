# terminal-tasks

![tasks](https://github.com/Jeevesh692/terminal-tasks/actions/workflows/tasks.yml/badge.svg)

Terminal tasks in the format AI coding agents are graded on. Each task gives an agent a Linux container and an instruction, and hidden pytest checks decide whether it succeeded.

## What's in a task

| Part | File | Purpose |
|---|---|---|
| Environment | `Dockerfile` | The container the agent works in. It holds only the input files. |
| Instruction | `instruction.md` | What to produce, and exactly what counts as correct. |
| Oracle | `solution.sh` | A reference solution that proves the task can be solved. |
| Checks | `tests/test_outputs.py` | pytest checks on the result. Mounted only when grading, so the agent can't read them. |

## Layout

```
terminal-tasks/
├── scripts/
│   ├── run_task.sh       build → checks fail on an untouched container → run solution → checks pass
│   ├── count_tests.sh    count test functions in a folder
│   └── repo_report.sh    summary report on any Python repo
└── tasks/
    ├── _template/        starting point for new tasks
    ├── task-01/          clean a dirty broker price export
    ├── task-02/          daily P&L per forex trading day from two brokers in different timezones
    └── task-03/          debug a small trade-stats library until its tests pass
```

## Run a task

Needs Docker and bash.

```
git clone https://github.com/Jeevesh692/terminal-tasks.git
cd terminal-tasks
scripts/run_task.sh task-01
```

Expected output (the last two lines, after Docker's build log):

```
untouched: FAIL (expected)
oracle: PASS
```

The script exits 0 only when both lines look like that. To check every task in one go:

```
for t in task-01 task-02 task-03; do scripts/run_task.sh "$t" || echo "$t: FAILED"; done
```

## Tasks

| Task | What it tests | The trap | Claude Code |
|---|---|---|---|
| task-01 | Cleaning a dirty broker CSV export | Windows line endings, a header repeated mid-file, an empty field, out-of-order rows | Not run yet |
| task-02 | Daily P&L per forex trading day from a New York broker and a Berlin broker | The 17:00 New York close across both the US and EU clock changes, a Sunday-evening trade, re-sent duplicate trades, totals that land on half a cent | Solved: Opus, Sonnet 4.6 and Haiku 5.5 each passed 11/11 checks. Haiku wrote a dedupe bug and caught it with its own check; Sonnet took about 5x longer |
| task-03 | Debugging a library you didn't write: make its test suite pass without touching the tests | Two root causes. Day-first dates are sorted as text, and a mutable default argument only breaks things when tests run together, so `test_summary` fails with a different number when run alone. Patching `report.py` makes the visible tests pass but fails the hidden checks | Not run yet |

task-02 shows that a clearly specified data task is easy for current models, even with traps in it. task-03 was built as a debugging task for that reason. The checks for task-02 were tested against four deliberately wrong solutions (midnight UTC cutoff, fixed 22:00 UTC cutoff, float rounding, no dedupe) and each one fails them.

How each task was built, and what went wrong along the way, is in [BUILD_LOG.md](BUILD_LOG.md).
