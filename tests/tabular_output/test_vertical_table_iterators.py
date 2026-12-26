"""Test single-pass inputs to the vertical table formatter."""

import pytest

from cli_helpers.tabular_output.vertical_table_adapter import vertical_table


@pytest.mark.parametrize("headers", [("名前", "age"), ()])
def test_vertical_table_iterators(headers):
    rows = [("Alice", "30"), ("Bob", "41")]
    expected = list(vertical_table(rows, headers))
    actual = vertical_table(map(iter, rows), iter(headers))
    assert list(actual) == expected


def test_vertical_table_without_headers_from_row_iterator():
    rows = [("Alice", "30"), ("Bob", "41")]
    expected = list(vertical_table(rows, []))
    assert list(vertical_table(iter(rows), [])) == expected
    assert list(vertical_table(iter([]), [])) == []
