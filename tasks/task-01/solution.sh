#!/usr/bin/env bash
# solution.sh: reference solution for task-01. Reads /task/prices.csv, writes /task/clean.csv.
set -euo pipefail

# Input and output paths. Override with IN=... OUT=... to test outside the container.

IN="${IN:-/task/prices.csv}"
OUT="${OUT:-/task/clean.csv}"

# Temp folder for intermediate files, removed on exit even if the script fails.
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

# is_valid_row: return 0 if the row has 5 non-empty fields, 1 otherwise.

is_valid_row(){
    local row="$1"
    local -a fields
    IFS=, read -r -a fields <<< "$row"
    if ((${#fields[@]} != 5)); then
        return 1
    fi
    local val
    for val in "${fields[@]}"; do
        if [[ -z "$val" ]]; then
            return 1
        fi
    done
    return 0

}

# Stop early if the input file is missing.

if [[ ! -f "$IN" ]]; then
  echo "error: '$IN' input file is missing" >&2
  exit 1
fi


# Strip Windows carriage returns (\r) so every line ends cleanly.

tr -d '\r' < "$IN" > "$TMP_DIR/cleaned_file.csv"


# Write the header line once.

HEADER="$(head -n 1 "$TMP_DIR/cleaned_file.csv")"
echo "$HEADER" > "$OUT"

# Keep valid data rows; skip repeated headers, blank lines and broken rows.
touch "$TMP_DIR/rows_file.csv"

while IFS= read -r line || [[ -n "$line" ]]; do 
    if [[ "$line" == "$HEADER" ]]; then
        continue
    fi
    if is_valid_row "$line"; then
        echo "$line" >> "$TMP_DIR/rows_file.csv" 
    fi
done < "$TMP_DIR/cleaned_file.csv"

# Sort the kept rows by time and add them under the header.


LC_ALL=C sort "$TMP_DIR/rows_file.csv" >> "$OUT"

exit 0