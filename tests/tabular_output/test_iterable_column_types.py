"""Column type iterables in numeric preprocessors and the formatter."""

import pytest

from cli_helpers.tabular_output import format_output
from cli_helpers.tabular_output.preprocessors import align_decimals, format_numbers


@pytest.mark.parametrize(
    "types", [iter, lambda values: dict(enumerate(values)).values()]
)
@pytest.mark.parametrize(
    "preprocess, expected",
    [
        (align_decimals, [["  1.5", 1234], ["100.75", 5678]]),
        (format_numbers, [[1.5, "1,234"], [100.75, "5,678"]]),
    ],
)
def test_numeric_preprocessors_accept_iterable_column_types(
    types, preprocess, expected
):
    data, _ = preprocess(
        [(1.5, 1234), (100.75, 5678)],
        ("price", "count"),
        column_types=types((float, int)),
        integer_format=",",
    )
    assert list(data) == expected


def test_numeric_preprocessors_share_column_types():
    lines = format_output(
        [(1.5, 1234), (100.75, 5678)],
        ("price", "count"),
        "csv",
        preprocessors=(align_decimals, format_numbers),
        column_types=iter((float, int)),
        integer_format=",",
    )
    assert list(lines) == ["price,count", '  1.5,"1,234"', '100.75,"5,678"']


@pytest.mark.parametrize("preprocess", [align_decimals, format_numbers])
def test_empty_type_iterator_leaves_numbers_alone(preprocess):
    rows = [(1234,)]
    data, _ = preprocess(rows, ("count",), column_types=iter(()), integer_format=",")
    assert list(data) == rows
