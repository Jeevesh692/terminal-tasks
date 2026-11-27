"""Checks for task-01: /task/clean.csv must be a cleaned copy of /task/prices.csv."""

# Imports: Path from pathlib, and pytest (for the fixture decorator).
from pathlib import Path
import pytest

# Fixed paths inside the container: /task/clean.csv and /task/prices.csv.
CLEAN_CSV = Path("/task/clean.csv")
RAW_CSV = Path("/task/prices.csv")
# expected.csv lives next to this test file. Build its path from Path(__file__).parent.
TEST_DIR = Path(__file__).parent
EXPECTED_CSV = TEST_DIR / "expected.csv"

# Fixture: decorate with @pytest.fixture
@pytest.fixture
def clean_lines():
    """Lines of clean.csv as a list of strings, without line endings."""
    return CLEAN_CSV.read_text(encoding="utf-8").splitlines()


# Fixture: decorate with @pytest.fixture
@pytest.fixture
def expected_lines():
    """Lines of expected.csv as a list of strings, without line endings."""
    return EXPECTED_CSV.read_text(encoding="utf-8").splitlines()


def test_clean_csv_exists():
    """clean.csv was written to /task."""
    assert CLEAN_CSV.is_file()


def test_no_carriage_returns():
    """clean.csv uses LF line endings only, with no carriage returns."""
    data = CLEAN_CSV.read_bytes()
    assert b"\r" not in data

def test_single_header(clean_lines, expected_lines):
    """The header appears exactly once, as the first line."""
    assert clean_lines[0] == expected_lines[0]
    assert clean_lines.count(clean_lines[0]) == 1


def test_bad_row_removed(clean_lines, expected_lines):
    """The row with an empty field is gone and the row count matches expected.csv."""
    for line in clean_lines:
        fields = line.split(",")
        assert "" not in fields, line
    assert len(clean_lines) == len(expected_lines)


def test_sorted_by_time(clean_lines):
    """Rows are in time order, oldest first."""
    times = []
    for line in clean_lines[1:]:
        fields = line.split(",")
        times.append(fields[0])
    assert times == sorted(times)


def test_matches_expected(clean_lines, expected_lines):
    """Every row matches expected.csv exactly."""
    assert clean_lines == expected_lines


def test_prices_untouched():
    """prices.csv was not cleaned in place: it still has its Windows line endings."""
    assert b"\r\n" in RAW_CSV.read_bytes()
