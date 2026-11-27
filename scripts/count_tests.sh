#!/usr/bin/env bash
# count_tests.sh: count pytest test functions (def test_) in test_*.py files under a folder.
# Usage: count_tests.sh <folder>   Exit codes: 0 ok, 1 not a folder, 2 no argument.
set -euo pipefail

if [[ $# -eq 0 ]]; then
  echo "usage: $(basename "$0") <folder>" >&2
  exit 2
fi

if [[ ! -d "$1" ]]; then
  echo "error: "$1" is not a folder" >&2
  exit 1
fi

{ grep -r --include='test_*.py' --exclude-dir={.venv,.git,mutants,.pytest_cache} "def test_" "$1" || true; } | wc -l
exit 0