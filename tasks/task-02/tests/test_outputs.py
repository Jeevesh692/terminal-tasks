"""Checks for task-02: /task/daily_pnl.csv must hold the correct P&L per forex trading day."""

from pathlib import Path

import pytest

# Fixed path inside the container: /task/daily_pnl.csv.
PNL_CSV = Path("/task/daily_pnl.csv")
# expected.csv lives next to this test file.
TEST_DIR = Path(__file__).parent
EXPECTED_CSV = TEST_DIR / "expected.csv"


@pytest.fixture
def output_lines():
    """Lines of daily_pnl.csv as a list of strings, without line endings."""
    return PNL_CSV.read_text(encoding="utf-8").splitlines()


@pytest.fixture
def expected_lines():
    """Lines of expected.csv as a list of strings, without line endings."""
    return EXPECTED_CSV.read_text(encoding="utf-8").splitlines()


def row_for(lines, day):
    """Return the line for one date (e.g. "2025-03-10"), or None if that date has no row."""
    return next((line for line in lines if line.startswith(day + ",")), None)


def assert_rows_match(output_lines, expected_lines, days):
    """Assert that each date's row in the output is exactly its row in expected.csv."""
    for day in days:
        expected_row = row_for(expected_lines, day)
        assert expected_row is not None, f"{day} missing from expected.csv"
        assert row_for(output_lines, day) == expected_row, day


def test_output_exists():
    """daily_pnl.csv was written to /task."""
    assert PNL_CSV.is_file()


def test_header(output_lines):
    """The first line is exactly date,pnl."""
    assert output_lines[0] == "date,pnl"


def test_no_carriage_returns():
    """daily_pnl.csv uses LF line endings only."""
    assert b"\r" not in PNL_CSV.read_bytes()


def test_two_decimal_format(output_lines):
    """Every pnl value has exactly two decimals."""
    for line in output_lines[1:]:
        parts = line.split(",")[1].split(".")
        assert len(parts) == 2 and len(parts[1]) == 2, line


def test_close_at_17_new_york(output_lines, expected_lines):
    """A New York trade at 16:59 stays on 2025-03-06; one at exactly 17:00 counts on 2025-03-07."""
    assert_rows_match(output_lines, expected_lines, ["2025-03-06", "2025-03-07"])


def test_sunday_evening_counts_on_monday(output_lines, expected_lines):
    """The New York Sunday 18:30 trade on 2025-03-09 counts on Monday 2025-03-10; there is no 2025-03-09 row."""
    assert row_for(output_lines, "2025-03-09") is None
    assert_rows_match(output_lines, expected_lines, ["2025-03-10"])


def test_berlin_after_us_clock_change(output_lines, expected_lines):
    """Berlin 22:30 on 2025-03-12 is 17:30 in New York (US on EDT, Berlin still on CET), so it counts on 2025-03-13."""
    assert_rows_match(output_lines, expected_lines, ["2025-03-12", "2025-03-13"])


def test_berlin_after_eu_clock_change(output_lines, expected_lines):
    """Berlin 22:05 on 2025-03-27 and 23:30 on 2025-03-31 are after 17:00 in New York, so they count on the next trading date."""
    assert_rows_match(output_lines, expected_lines, ["2025-03-27", "2025-03-28", "2025-03-31", "2025-04-01"])


def test_duplicates_counted_once(output_lines, expected_lines):
    """A trade_id that appears twice is counted once (2025-03-07 and 2025-04-01)."""
    assert_rows_match(output_lines, expected_lines, ["2025-03-07", "2025-04-01"])


def test_half_cents_round_away_from_zero(output_lines, expected_lines):
    """Totals ending in half a cent round away from zero (2025-03-11, 2025-03-13, 2025-04-01)."""
    assert_rows_match(output_lines, expected_lines, ["2025-03-11", "2025-03-13", "2025-04-01"])


def test_matches_expected(output_lines, expected_lines):
    """Every row matches expected.csv exactly."""
    assert output_lines == expected_lines
