# -*- coding: utf-8 -*-
"""Test the json output adapter."""

from __future__ import unicode_literals

import datetime
import json
import uuid
from decimal import Decimal

import pytest

from cli_helpers.tabular_output import format_output, json_output_adapter


def test_jsonl_wrapper():
    """Test the jsonl output adapter."""
    # Test jsonl output.
    data = [["ab\r\nc", 1], ["d", 456]]
    headers = ["letters", "number"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"letters":"ab\\r\\nc","number":1}\n{"letters":"d","number":456}"""
    )


def test_unicode_with_jsonl():
    """Test that the jsonl wrapper can pass through non-ascii characters."""
    data = [["观音", 1], ["Ποσειδῶν", 456]]
    headers = ["letters", "number"]
    output = json_output_adapter.adapter(data, headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"letters":"观音","number":1}\n{"letters":"Ποσειδῶν","number":456}"""
    )


def test_decimal_with_jsonl():
    """Test that the jsonl wrapper can pass through Decimal values."""
    data = [["ab\r\nc", 1], ["d", Decimal("4.56")]]
    headers = ["letters", "number"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"letters":"ab\\r\\nc","number":1}\n{"letters":"d","number":4.56}"""
    )


def test_null_with_jsonl():
    """Test that the jsonl wrapper can pass through null values."""
    data = [["ab\r\nc", None], ["d", None]]
    headers = ["letters", "value"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"letters":"ab\\r\\nc","value":null}\n{"letters":"d","value":null}"""
    )


def test_unicode_with_jsonl_esc():
    """Test that the jsonl_escaped wrapper JSON-escapes non-ascii characters."""
    data = [["观音", 1], ["Ποσειδῶν", 456]]
    headers = ["letters", "number"]
    output = json_output_adapter.adapter(data, headers, table_format="jsonl_escaped")
    assert (
        "\n".join(output)
        == """{"letters":"\\u89c2\\u97f3","number":1}\n{"letters":"\\u03a0\\u03bf\\u03c3\\u03b5\\u03b9\\u03b4\\u1ff6\\u03bd","number":456}"""
    )


def test_non_json_values_with_jsonl():
    """Test that the jsonl wrapper writes values JSON can't represent as strings
    and keeps numbers numeric."""
    data = [
        [
            datetime.datetime(2026, 12, 4, 10, 30),
            datetime.date(2026, 12, 4),
            uuid.UUID(int=1),
            1,
            1.5,
            Decimal("2.5"),
        ]
    ]
    headers = ["timestamp", "date", "id", "int", "float", "decimal"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"timestamp":"2026-12-04 10:30:00","date":"2026-12-04","id":"00000000-0000-0000-0000-000000000001","int":1,"float":1.5,"decimal":2.5}"""
    )


def test_decimal_precision_with_jsonl():
    """Test that the jsonl wrapper writes Decimal values exactly."""
    data = [[Decimal("9007199254740993"), Decimal("0.30000000000000000001")]]
    headers = ["big", "precise"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert (
        "\n".join(output)
        == """{"big":9007199254740993,"precise":0.30000000000000000001}"""
    )


def test_non_finite_numbers_with_jsonl():
    """Test that the jsonl wrapper writes NaN and Infinity as null, since bare
    NaN and Infinity are not valid JSON."""
    data = [
        [
            Decimal("NaN"),
            Decimal("-Infinity"),
            float("nan"),
            float("inf"),
            float("-inf"),
        ]
    ]
    headers = ["dnan", "dinf", "fnan", "finf", "fninf"]
    for table_format in ("jsonl", "jsonl_escaped"):
        output = json_output_adapter.adapter(
            iter(data), headers, table_format=table_format
        )
        line = "\n".join(output)
        assert (
            line == """{"dnan":null,"dinf":null,"fnan":null,"finf":null,"fninf":null}"""
        )
        json.loads(line, parse_constant=lambda c: pytest.fail(c))


@pytest.mark.parametrize("table_format", ["jsonl", "jsonl_escaped"])
def test_nested_binary_values_with_jsonl(table_format):
    values = [memoryview(b"\x00\xff"), b"text", bytearray(b"\x80")]
    data = [[values, {"value": memoryview(b"abc")}]]
    output = format_output(data, ["arr", "obj"], table_format)
    assert json.loads(next(iter(output))) == {
        "arr": ["0x00ff", "text", "0x80"],
        "obj": {"value": "abc"},
    }


@pytest.mark.parametrize("table_format", ["jsonl", "jsonl_escaped"])
def test_nested_keys_with_the_same_json_name(table_format):
    rows = [[[{"1": "text", 1: "number", "1_1": "reserved"}, {None: 0, "null": 1}]]]
    output = format_output(rows, ["items"], table_format)
    assert json.loads(next(iter(output))) == {
        "items": [
            {"1": "text", "1_2": "number", "1_1": "reserved"},
            {"null": 0, "null_1": 1},
        ]
    }


def test_nested_numbers_with_jsonl():
    """Test that Decimal and NaN values nested in lists and dicts are handled
    like top-level values."""
    data = [[[Decimal("1.5"), float("nan")], {"a": Decimal("2"), "b": (1, None)}]]
    headers = ["arr", "obj"]
    output = json_output_adapter.adapter(iter(data), headers, table_format="jsonl")
    assert "\n".join(output) == """{"arr":[1.5,null],"obj":{"a":2,"b":[1,null]}}"""


@pytest.mark.parametrize("table_format", ["jsonl", "jsonl_escaped"])
@pytest.mark.parametrize(
    "headers, keys",
    [
        (["id", "name", "id"], ["id", "name", "id_1"]),
        (["id", "id", "id"], ["id", "id_1", "id_2"]),
        (["id", "id", "id_1"], ["id", "id_2", "id_1"]),
        ([b"id", "id", "ID"], ["id", "id_1", "ID"]),
        ([1, "1", None], ["1", "1_1", "null"]),
    ],
)
def test_repeated_column_names_with_jsonl(table_format, headers, keys):
    """Test that the values of repeated column names are all written."""
    data = [["a", "b", "c"], ["d", "e", "f"]]
    output = format_output(iter(data), headers, format_name=table_format)
    rows = [json.loads(row, object_pairs_hook=list) for row in output]
    assert rows == [list(zip(keys, row)) for row in data]


def test_repeated_column_names_skip_reserved_suffixes():
    headers = ["id", "id", "id_1", "id", "id_3", "id_1", "id"]
    keys = ["id", "id_2", "id_1", "id_4", "id_3", "id_1_1", "id_5"]
    row = list(range(len(headers)))
    output = format_output([row], headers, format_name="jsonl")
    assert json.loads(next(output), object_pairs_hook=list) == list(zip(keys, row))
