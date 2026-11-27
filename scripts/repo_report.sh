#!/usr/bin/env bash
# repo_report.sh: summarise a Python repo (line counts, TODOs, recent changes, largest files).
# Usage: repo_report.sh <repo-path>   Writes report.txt in the current folder.
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "Usage: $0 <repo-path>" >&2
  exit 1
fi

repo="$1"

if [ ! -d "$repo" ]; then
  echo "Error: '$repo' is not a directory" >&2
  exit 1
fi

{
  echo "== Lines per .py file =="
  find "$repo" -type f -name "*.py" \
    -not -path "*/.venv/*" \
    -not -path "*/.git/*" \
    -exec wc -l {} + | sort -n
  echo ""

  echo "== TODOs =="
  # '|| true' prevents set -e from exiting if grep finds zero TODOs (exit code 1)
  grep -rn --include="*.py" --exclude-dir={.venv,.git} "TODO" "$repo" || true
  echo ""

  echo "== Changed in the last day =="
  find "$repo" -type f -mtime -1 \
    -not -path "*/.venv/*" \
    -not -path "*/.git/*" \
    -not -path "*/__pycache__/*" \
    -not -path "*/mutants/*" \
    -not -path "*/.pytest_cache/*"
  echo ""

  echo "== 5 largest files =="
  find "$repo" -type f \
    -not -path "*/.venv/*" \
    -not -path "*/.git/*" \
    -not -path "*/__pycache__/*" \
    -printf '%s %p\n' | sort -rn | head -n 5
} > report.txt

echo "Report saved to report.txt"