# terminal-tasks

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
    └── task-01/          clean a dirty broker price export
```

## Run a task

Needs Docker and bash.

```
git clone https://github.com/Jeevesh692/terminal-tasks.git
cd terminal-tasks
scripts/run_task.sh task-01
```

Expected output:

```
untouched: FAIL (expected)
oracle: PASS
```

## Tasks

| Task | What it tests | The trap | Claude Code |
|---|---|---|---|
| task-01 | Cleaning a dirty broker CSV export | Windows line endings, a header repeated mid-file, an empty field, out-of-order rows | Not run yet |