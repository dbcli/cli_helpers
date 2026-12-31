# -*- coding: utf-8 -*-
"""Test the generic output formatter interface."""

from __future__ import unicode_literals

from decimal import Decimal
from textwrap import dedent

import pytest

from cli_helpers import utils
from cli_helpers.compat import HAS_PYGMENTS, binary_type, text_type
from cli_helpers.tabular_output import TabularOutputFormatter, format_output
from cli_helpers.tabular_output.preprocessors import convert_to_undecoded_string
from cli_helpers.utils import strip_ansi

if HAS_PYGMENTS:
    from pygments.style import Style
    from pygments.token import Token


def test_tabular_output_formatter():
    """Test the TabularOutputFormatter class."""
    headers = ["text", "numeric"]
    data = [
        ["abc", Decimal(1)],
        ["defg", Decimal("11.1")],
        ["hi", Decimal("1.1")],
        ["Pablo\rß\n", 0],
    ]
    expected = dedent(
        """\
        +-------+---------+
        | text  | numeric |
        +-------+---------+
        | abc   | 1       |
        | defg  | 11.1    |
        | hi    | 1.1     |
        | Pablo | 0       |
        | ß     |         |
        +-------+---------+"""
    )

    print(expected)
    print(
        "\n".join(
            TabularOutputFormatter().format_output(
                iter(data), headers, format_name="ascii"
            )
        )
    )
    assert expected == "\n".join(
        TabularOutputFormatter().format_output(iter(data), headers, format_name="ascii")
    )


def test_tabular_output_escaped():
    """Test the ascii_escaped output format."""
    headers = ["text", "numeric"]
    data = [
        ["abc", Decimal(1)],
        ["defg", Decimal("11.1")],
        ["hi", Decimal("1.1")],
        ["Pablo\rß\n", 0],
    ]
    expected = dedent(
        """\
        +------------+---------+
        | text       | numeric |
        +------------+---------+
        | abc        | 1       |
        | defg       | 11.1    |
        | hi         | 1.1     |
        | Pablo\\rß\\n | 0       |
        +------------+---------+"""
    )

    print(expected)
    print(
        "\n".join(
            TabularOutputFormatter().format_output(
                iter(data), headers, format_name="ascii_escaped"
            )
        )
    )
    assert expected == "\n".join(
        TabularOutputFormatter().format_output(
            iter(data), headers, format_name="ascii_escaped"
        )
    )


def test_tabular_output_escaped_headers():
    """Test that a line break in a header doesn't break the table."""
    headers = ["max(\n  id\r\n)", "name"]
    data = [[1, "a\nb"]]
    expected = dedent(
        """\
        +-----------------+------+
        | max(\\n  id\\r\\n) | name |
        +-----------------+------+
        | 1               | a\\nb |
        +-----------------+------+"""
    )

    assert expected == "\n".join(
        TabularOutputFormatter().format_output(
            data, iter(headers), format_name="ascii_escaped"
        )
    )


def test_tabular_output_mysql():
    """Test the mysql output format."""
    headers = ["text", "numeric"]
    data = [
        ["abc", Decimal(1)],
        ["defg", Decimal("11.1")],
        ["hi", Decimal("1.1")],
        ["Pablo\rß\n", 0],
    ]
    expected = dedent(
        """\
        +-------+---------+
        | text  | numeric |
        +-------+---------+
        | abc   |       1 |
        | defg  |    11.1 |
        | hi    |     1.1 |
        | Pablo |       0 |
        | ß     |         |
        +-------+---------+"""
    )

    print(expected)
    print(
        "\n".join(
            TabularOutputFormatter().format_output(
                iter(data), headers, format_name="mysql"
            )
        )
    )
    assert expected == "\n".join(
        TabularOutputFormatter().format_output(iter(data), headers, format_name="mysql")
    )


def test_tabular_output_mysql_unicode():
    """Test the mysql_unicode output format."""
    headers = ["text", "numeric"]
    data = [
        ["abc", Decimal(1)],
        ["defg", Decimal("11.1")],
        ["hi", Decimal("1.1")],
        ["Pablo\rß\n", 0],
    ]
    expected = dedent(
        """\
        ┌───────┬─────────┐
        │ text  │ numeric │
        ├───────┼─────────┤
        │ abc   │       1 │
        │ defg  │    11.1 │
        │ hi    │     1.1 │
        │ Pablo │       0 │
        │ ß     │         │
        └───────┴─────────┘"""
    )

    print(expected)
    print(
        "\n".join(
            TabularOutputFormatter().format_output(
                iter(data), headers, format_name="mysql_unicode"
            )
        )
    )
    assert expected == "\n".join(
        TabularOutputFormatter().format_output(
            iter(data), headers, format_name="mysql_unicode"
        )
    )


def test_tabular_format_output_wrapper():
    """Test the format_output wrapper."""
    data = [["1", None], ["2", "Sam"], ["3", "Joe"]]
    headers = ["id", "name"]
    expected = dedent(
        """\
        +----+------+
        | id | name |
        +----+------+
        | 1  | N/A  |
        | 2  | Sam  |
        | 3  | Joe  |
        +----+------+"""
    )

    assert expected == "\n".join(
        format_output(iter(data), headers, format_name="ascii", missing_value="N/A")
    )


def test_additional_preprocessors():
    """Test that additional preprocessors are run."""

    def hello_world(data, headers, **_):
        def hello_world_data(data):
            for row in data:
                for i, value in enumerate(row):
                    if value == "hello":
                        row[i] = "{}, world".format(value)
                yield row

        return hello_world_data(data), headers

    data = [["foo", None], ["hello!", "hello"]]
    headers = "ab"

    expected = dedent(
        """\
        +--------+--------------+
        | a      | b            |
        +--------+--------------+
        | foo    | hello        |
        | hello! | hello, world |
        +--------+--------------+"""
    )

    assert expected == "\n".join(
        TabularOutputFormatter().format_output(
            iter(data),
            headers,
            format_name="ascii",
            preprocessors=(hello_world,),
            missing_value="hello",
        )
    )


def test_format_name_attribute():
    """Test the the format_name attribute be set and retrieved."""
    formatter = TabularOutputFormatter(format_name="plain")
    assert formatter.format_name == "plain"
    formatter.format_name = "simple"
    assert formatter.format_name == "simple"

    with pytest.raises(ValueError):
        formatter.format_name = "foobar"


def test_headless_tabulate_format():
    """Test that a headless formatter doesn't display headers"""
    formatter = TabularOutputFormatter(format_name="minimal")
    headers = ["text", "numeric"]
    data = [["a"], ["b"], ["c"]]
    expected = "a\nb\nc"
    assert expected == "\n".join(formatter.format_output(iter(data), headers))


def test_unsupported_format():
    """Test that TabularOutputFormatter rejects unknown formats."""
    formatter = TabularOutputFormatter()

    with pytest.raises(ValueError):
        formatter.format_name = "foobar"

    with pytest.raises(ValueError):
        formatter.format_output((), (), format_name="foobar")


def test_supported_json_formats():
    """Test that the JSONl formats are known."""
    formatter = TabularOutputFormatter()
    assert "jsonl" in formatter.supported_formats
    assert "jsonl_escaped" in formatter.supported_formats


def test_tabulate_ansi_escape_in_default_value():
    """Test that ANSI escape codes work with tabulate."""

    data = [["1", None], ["2", "Sam"], ["3", "Joe"]]
    headers = ["id", "name"]

    styled = format_output(
        iter(data),
        headers,
        format_name="psql",
        missing_value="\x1b[38;5;10mNULL\x1b[39m",
    )
    unstyled = format_output(
        iter(data), headers, format_name="psql", missing_value="NULL"
    )

    stripped_styled = [strip_ansi(s) for s in styled]

    assert list(unstyled) == stripped_styled


@pytest.mark.skipif(not HAS_PYGMENTS, reason="requires the Pygments library")
@pytest.mark.parametrize("max_field_width", [4, 6, 10, None])
def test_truncated_missing_value_keeps_its_style(max_field_width):
    """Test that truncating a styled missing value doesn't cut its escape codes."""

    class NullStyle(Style):
        styles = {Token.Output.Null: "#0f0"}

    def output(style=None):
        lines = format_output(
            [["abc", None]],
            ["h1", "h2"],
            "ascii",
            style=style,
            missing_value="<null>",
            max_field_width=max_field_width,
        )
        return "\n".join(lines)

    styled = output(NullStyle)
    text = "<..." if max_field_width == 4 else "<null>"
    assert utils.style_field(Token.Output.Null, text, NullStyle) in styled
    assert strip_ansi(styled) == output()


def test_get_type():
    """Test that _get_type returns the expected type."""
    formatter = TabularOutputFormatter()

    tests = (
        (1, int),
        (2.0, float),
        (b"binary", binary_type),
        (bytearray(b"binary"), binary_type),
        (memoryview(b"binary"), binary_type),
        ("text", text_type),
        (None, type(None)),
        ((), text_type),
    )

    for value, data_type in tests:
        assert data_type is formatter._get_type(value)


@pytest.mark.parametrize(
    "format_name, expected",
    [
        ("csv", ["a,b", "1,2", "3,4"]),
        ("jsonl", ['{"a":"1","b":"2"}', '{"a":"3","b":"4"}']),
    ],
)
def test_infer_column_types_from_iterator_rows(format_name, expected):
    rows = (map(str, row) for row in [(1, 2), (3, 4)])
    assert list(format_output(rows, ["a", "b"], format_name)) == expected


@pytest.mark.parametrize("format_name", ["csv", "jsonl", "vertical"])
@pytest.mark.parametrize("binary", [memoryview, bytearray])
def test_binary_output(format_name, binary):
    """Psycopg 2 returns memoryviews and DuckDB fetchnumpy returns bytearrays."""
    headers = ["id", "payload"]
    rows = [(1, "雪".encode()), (2, b"\x00\xff"), (3, None)]
    values = [(i, binary(b) if b is not None else None) for i, b in rows]
    assert list(format_output(values, headers, format_name)) == list(
        format_output(rows, headers, format_name)
    )


@pytest.mark.parametrize("value", [memoryview(b"a-b")[::2], bytearray(b"ab")])
def test_undecoded_binary_output(value):
    output = format_output(
        [(value,)],
        ["payload"],
        "csv",
        preprocessors=(convert_to_undecoded_string,),
    )
    assert list(output) == ["payload", "0x6162"]


def test_provide_column_types():
    """Test that provided column types are passed to preprocessors."""
    expected_column_types = (bool, float)
    data = ((1, 1.0), (0, 2))
    headers = ("a", "b")

    def preprocessor(data, headers, column_types=(), **_):
        assert expected_column_types == column_types
        return data, headers

    format_output(
        data,
        headers,
        "csv",
        column_types=expected_column_types,
        preprocessors=(preprocessor,),
    )


def test_enforce_iterable():
    """Test that all output formatters accept iterable"""
    formatter = TabularOutputFormatter()
    loremipsum = (
        "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod".split(
            " "
        )
    )

    for format_name in formatter.supported_formats:
        formatter.format_name = format_name
        try:
            next(formatter.format_output(zip(loremipsum), ["lorem"]))
        except TypeError:
            assert False, "{0} doesn't return iterable".format(format_name)


@pytest.mark.parametrize(
    "extra_kwargs",
    [
        {},
        {"style": "default"},
        {"style": "colorful"},
    ],
)
def test_all_text_type(extra_kwargs):
    """Test the TabularOutputFormatter class."""
    data = [[1, "", None, Decimal(2)]]
    headers = ["col1", "col2", "col3", "col4"]
    output_formatter = TabularOutputFormatter()
    for format_name in output_formatter.supported_formats:
        for row in output_formatter.format_output(
            iter(data), headers, format_name=format_name, **extra_kwargs
        ):
            assert isinstance(row, text_type), "not text for {}".format(format_name)


@pytest.mark.parametrize(
    "column",
    [
        [1.2, 10.34],
        [Decimal("1.2"), Decimal("10.34")],
        [1, 1.2, Decimal("10.34"), None],
    ],
)
def test_inferred_float_column_type(column):
    formatter = TabularOutputFormatter()
    assert formatter._get_column_type(column) is float


def test_column_type_stops_at_text():
    def column():
        yield None
        yield 1
        yield "name"
        pytest.fail("More values cannot change a text column's type")

    assert TabularOutputFormatter()._get_column_type(column()) is text_type


def test_column_types_with_ragged_rows():
    rows = [(1, None), (2.5,), ("three", b"b", None), (4, "c", None, 1)]
    assert TabularOutputFormatter()._get_column_types(rows) == [
        text_type,
        text_type,
        type(None),
        int,
    ]


@pytest.mark.parametrize("number_type", [float, Decimal])
def test_format_numbers_with_inferred_types(number_type):
    from cli_helpers.tabular_output.preprocessors import format_numbers

    formatter = TabularOutputFormatter(format_name="psql")
    output = "\n".join(
        formatter.format_output(
            iter([(number_type("123456.78"), number_type("2.5"))]),
            ["f", "n"],
            preprocessors=(format_numbers,),
            float_format=",.2f",
            disable_numparse=True,
        )
    )
    assert "123,456.78" in output
    assert "2.50" in output


@pytest.mark.parametrize("number_type", [float, Decimal])
def test_align_decimals_with_inferred_types(number_type):
    from cli_helpers.tabular_output.preprocessors import align_decimals

    formatter = TabularOutputFormatter()
    data = [(number_type("1.2"),), (number_type("10.34"),)]
    result, headers = align_decimals(
        data, ["n"], column_types=formatter._get_column_types(data)
    )
    assert list(result) == [[" 1.2"], ["10.34"]]
    assert headers == ["n"]
