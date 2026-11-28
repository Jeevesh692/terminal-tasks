#!/usr/bin/env bash
# solution.sh: reference solution for task-02. Reads /task/broker_a.csv and /task/broker_b.csv, writes /task/daily_pnl.csv.
set -euo pipefail

# Input and output paths. Override with IN_A=... IN_B=... OUT=... to test outside the container.
IN_A="${IN_A:-/task/broker_a.csv}"
IN_B="${IN_B:-/task/broker_b.csv}"
OUT="${OUT:-/task/daily_pnl.csv}"

# Temp folder for intermediate files, removed on exit even if the script fails.
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

# to_utc_date: print the UTC date (YYYY-MM-DD) of a local "YYYY-MM-DD HH:MM" time in the given IANA timezone.
to_utc_date() {
    local ts="$1"
    local tz="$2"
    TZ=UTC date -d "TZ=\"$tz\" $ts" +%F
}

# convert_file: read one broker CSV (skipping its header) and append one "utc_date,pnl" line per trade.
convert_file() {
    local file="$1"
    local tz="$2"
    local ts symbol pnl
    while IFS=, read -r ts symbol pnl || [[ -n "$ts" ]]; do
        if [[ -z "$ts" ]]; then
            continue
        fi
        echo "$(to_utc_date "$ts" "$tz"),$pnl" >> "$TMP_DIR/utc_rows.csv"
    done < <(tail -n +2 "$file" | tr -d '\r')
}

# Convert both brokers, each with its own timezone.
: > "$TMP_DIR/utc_rows.csv"
convert_file "$IN_A" America/New_York
convert_file "$IN_B" Europe/Berlin

# Sum P&L per UTC date with exactly two decimals, sorted by date, under the header.
echo "date,pnl" > "$OUT"
LC_ALL=C awk -F, '{ total[$1] += $2 } END { for (d in total) printf "%s,%.2f\n", d, total[d] }' "$TMP_DIR/utc_rows.csv" \
    | LC_ALL=C sort >> "$OUT"

exit 0