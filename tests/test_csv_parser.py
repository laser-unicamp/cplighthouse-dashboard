from pathlib import Path

import pytest

from cplighthouse_tc_report.data_parsers.csv_parser import (
    CSVParser,
    KeyNotFound,
    MultipleOccurrences,
)

simple_csv_content = """TC_ID,TC_Title,TC_Category
62,Assertion Roulette,testing
63,Conditional Test Logic,testing
52,God Class,code"""

gap_analysis_path = (
    Path.cwd()
    / "cplighthouse_tc_report"
    / "data"
    / "Requisitos-Gap_Analysis - CSV-Modelo.csv"
)


@pytest.fixture
def simple_csv(tmp_path):
    csv_path = tmp_path / "test.csv"
    with open(csv_path, "w", encoding="utf-8") as file:
        file.write(simple_csv_content)
    return csv_path


def test_fetch_existing_row_by_key_should_return_correct_row(
    simple_csv,
):
    # given
    row_key = 63
    expected = {
        "TC_ID": "63",
        "TC_Title": "Conditional Test Logic",
        "TC_Category": "testing",
    }

    # when
    csv_parser = CSVParser(simple_csv)
    row = csv_parser.fetch_row_by_key("TC_ID", row_key)

    # then
    assert row == expected


def test_fetch_nonexistent_row_by_key_should_raise_key_not_found(
    simple_csv,
):
    # given
    row_key = "incorrec_key"

    csv_parser = CSVParser(simple_csv)
    # then
    with pytest.raises(KeyNotFound):
        # when
        csv_parser.fetch_row_by_key("TC_ID", row_key)


def test_fetch_row_with_duplicate_keys_should_raise_multiple_occurrences(
    simple_csv,
):
    # given
    row_key = "testing"

    csv_parser = CSVParser(simple_csv)
    # then
    with pytest.raises(MultipleOccurrences):
        # when
        csv_parser.fetch_row_by_key("TC_Category", row_key)


def test_fetch_existing_tc_by_id_returns_correct_title():
    # given
    tc_id = 69
    tc_expected_title = "Ignored Test"

    # when
    csv_parser = CSVParser(gap_analysis_path)
    tc = csv_parser.fetch_row_by_key(key_column="TC_ID", key_value=tc_id)

    # then
    assert tc["TC_Title"] == tc_expected_title


def test_fetch_nonexistent_tc_id_should_raise_key_not_found():
    # given
    tc_id = "incorrect_id"

    csv_parser = CSVParser(gap_analysis_path)
    # then
    with pytest.raises(KeyNotFound):
        # when
        csv_parser.fetch_row_by_key(key_column="TC_ID", key_value=tc_id)
