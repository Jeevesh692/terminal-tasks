#!/usr/bin/env bash
# run_task.sh: prove a task works. Builds its image, checks that an untouched container
# FAILS the tests, then that the reference solution PASSES them in a fresh container.
# Usage: run_task.sh <task-name>   e.g. run_task.sh task-01
# Exit codes: 0 both results as expected, 1 a result was wrong or the task is missing, 2 no argument.
set -euo pipefail

# Check the argument: no argument -> usage, exit 2.
if [[ $# -eq 0 ]]; then
  echo "usage: $(basename "$0") <task-name>" >&2
  exit 2
fi

# Go to the repo root (this script lives in scripts/), so it works from any folder.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# The task name and its folder; stop if the folder doesn't exist.
TASK="$1"
TASK_DIR="tasks/$TASK"
if [[ ! -d "$TASK_DIR" ]]; then
  echo "error: no task folder at '$TASK_DIR'" >&2
  exit 1
fi

# Build the task's image, tagged with the task name.
docker build -t "$TASK" "$TASK_DIR"

# Untouched check: run the tests in a fresh container with no solution. Expected to FAIL.
if docker run --rm \
    -v "$PWD/$TASK_DIR/tests:/tests:ro" \
    "$TASK" \
    pytest -q /tests; then
  UNTOUCHED="PASS"
else
  UNTOUCHED="FAIL"
fi

# Oracle check: run the reference solution, then the tests, in another fresh container. Expected to PASS.
if docker run --rm \
    -v "$PWD/$TASK_DIR/tests:/tests:ro" \
    -v "$PWD/$TASK_DIR/solution.sh:/solution.sh:ro" \
    "$TASK" \
    bash -c 'bash /solution.sh && pytest -q /tests'; then
  ORACLE="PASS"
else
  ORACLE="FAIL"
fi

# Summary: one line per check; exit 1 if either result was wrong.
STATUS=0
if [[ "$UNTOUCHED" == "FAIL" ]]; then
  echo "untouched: FAIL (expected)"
else
  echo "untouched: PASS"
  STATUS=1
fi
if [[ "$ORACLE" == "PASS" ]]; then
  echo "oracle: PASS"
else
  echo "oracle: FAIL"
  STATUS=1
fi
exit "$STATUS"