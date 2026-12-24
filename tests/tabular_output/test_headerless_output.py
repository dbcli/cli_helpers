"""Preprocessors must not require a header for each column."""

import pytest

from cli_helpers.tabular_output import format_output
from cli_helpers.tabular_output.preprocessors import align_decimals, quote_whitespaces


@pytest.mark.parametrize(
    "preprocess, rows, expected",
    [
        (align_decimals, [(1, 2.5), (2, 123.5)], ["1\t  2.5", "2\t123.5"]),
        (quote_whitespaces, [(1, " a "), (2, "b")], ["1\t' a '", "2\t'b'"]),
    ],
)
def test_headerless_output(preprocess, rows, expected):
    output = format_output(
        map(iter, rows), [], "tsv_noheader", preprocessors=(preprocess,)
    )
    assert list(output) == expected
