"""Checks for task-02: /task/daily_pnl.csv must hold the correct P&L per UTC day."""

# Imports: Path from pathlib, and pytest (for the fixture decorator).
from pathlib import Path
import pytest

# Fixed path inside the container: /task/daily_pnl.csv.
PNL_CSV = Path("/task/daily_pnl.csv")
# expected.csv lives next to this test file. Build its path from Path(__file__).parent.
TEST_DIR = Path(__file__).parent
EXPECTED_CSV = TEST_DIR / "expected.csv"

# Fixture: decorate with @pytest.fixture
@pytest.fixture
def output_lines():
    """Lines of daily_pnl.csv as a list of strings, without line endings."""
    return PNL_CSV.read_text(encoding="utf-8").splitlines()

# Fixture: decorate with @pytest.fixture
@pytest.fixture
def expected_lines():
    """Lines of expected.csv as a list of strings, without line endings."""
    return EXPECTED_CSV.read_text(encoding="utf-8").splitlines()

def row_for(lines, day):
    """Return the line for one date (e.g. "2025-03-10"), or None if that date has no row."""
    return next((line for line in lines if line.startswith(day + ",")), None)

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
        pnl = line.split(",")[1]
        parts = pnl.split(".")      
        assert len(parts) == 2 and len(parts[1]) == 2, line

def test_new_york_dst_day(output_lines, expected_lines):
    """The New York 19:30 trade on 2025-03-10 counts on 2025-03-10 UTC (EDT, UTC-4), not 2025-03-11."""
    expected_row = row_for(expected_lines, "2025-03-10")
    assert expected_row is not None
    assert row_for(output_lines, "2025-03-10") == expected_row


def test_berlin_dst_day(output_lines, expected_lines):
    """The Berlin 01:30 trade on 2025-04-01 counts on 2025-03-31 UTC (CEST, UTC+2), not 2025-04-01."""
    expected_row = row_for(expected_lines, "2025-03-31")
    assert expected_row is not None
    assert row_for(output_lines, "2025-03-31") == expected_row


def test_matches_expected(output_lines, expected_lines):
    """Every row matches expected.csv exactly."""
    assert output_lines == expected_lines

def test_duplicates_counted_once(output_lines, expected_lines):
    """A trade_id that appears twice is counted once (2025-03-07 and 2025-03-31)."""
    for day in ("2025-03-07", "2025-03-31"):
        expected_row = row_for(expected_lines, day)
        assert expected_row is not None, day
        assert row_for(output_lines, day) == expected_row, day


def test_half_cents_round_away_from_zero(output_lines, expected_lines):
    """Totals ending in half a cent round away from zero (2025-03-27, 2025-03-28, 2025-04-01)."""
    for day in ("2025-03-27", "2025-03-28", "2025-04-01"):
        expected_row = row_for(expected_lines, day)
        assert expected_row is not None, day
        assert row_for(output_lines, day) == expected_row, day