"""Test timestamp formats with values returned by database drivers."""

import sqlite3
from contextlib import closing
from datetime import date, datetime, time, timezone

import pytest

from cli_helpers.tabular_output import format_output
from cli_helpers.tabular_output.preprocessors import format_timestamps


def test_format_native_timestamps():
    stamp = datetime(2025, 2, 13, 9, 5, tzinfo=timezone.utc)
    headers = ["day", "clock", "stamp", "unchanged"]
    formats = {"day": "%d/%m/%Y", "clock": "%H:%M", "stamp": "%Y-%m-%d %H:%M %z"}
    data = [(date(2025, 2, 13), time(9, 5), stamp, stamp)]

    result, _ = format_timestamps(data, headers, formats)

    assert list(result) == [["13/02/2025", "09:05", "2025-02-13 09:05 +0000", stamp]]


def test_format_mixed_timestamps_in_csv():
    rows = [(date(2025, 2, 13),), ("2025-01-01T10:00:00",), ("unknown",)]
    lines = format_output(
        rows,
        ["created"],
        "csv",
        preprocessors=(format_timestamps,),
        column_date_formats={"created": "%d/%m/%Y"},
    )

    assert list(lines) == ["created", "13/02/2025", "01/01/2025", "unknown"]


def test_preserve_timestamp_cells_without_headers():
    rows = [("2025-02-13T09:05:00", "2025-02-14T10:05:00")]
    lines = format_output(
        rows,
        [],
        "csv-noheader",
        preprocessors=(format_timestamps,),
        column_date_formats={"created": "%d/%m/%Y"},
    )

    assert list(lines) == ["2025-02-13T09:05:00,2025-02-14T10:05:00"]


def test_format_timestamp_cells_with_partial_headers():
    data = [(date(2025, 2, 13), "2025-02-14T10:05:00"), (date(2025, 2, 15),)]
    result, headers = format_timestamps(
        map(iter, data), iter(("created",)), {"created": "%d/%m/%Y"}
    )

    assert list(result) == [["13/02/2025", "2025-02-14T10:05:00"], ["15/02/2025"]]
    assert list(headers) == ["created"]


@pytest.mark.parametrize(
    "value, date_format, expected",
    [
        ("09:05:30", "%H:%M", "09:05"),
        ("T09:05:30", "%H:%M", "09:05"),
        ("13:20", "%H:%M:%S", "13:20:00"),
        ("09:05:30.125", "%H:%M:%S.%f", "09:05:30.125000"),
        ("09:05:30+05:30", "%H:%M %z", "09:05 +0530"),
        ("09:05:30Z", "%H:%M %z", "09:05 +0000"),
        ("2025-02-13", "%d/%m/%Y", "13/02/2025"),
        ("2025-02-13T09:05:30", "%H:%M", "09:05"),
        ("12", "%H:%M", "12"),
        ("1234", "%H:%M", "1234"),
        ("123456", "%H:%M", "123456"),
        ("1234+05:00", "%H:%M", "1234+05:00"),
        ("not:time", "%H:%M", "not:time"),
        ("unknown", "%H:%M", "unknown"),
        ("24:00", "%H:%M", "24:00"),
        ("T24:00", "%H:%M", "T24:00"),
        ("24:00:00Z", "%H:%M", "24:00:00Z"),
        (None, "%H:%M", None),
        (930, "%H:%M", 930),
    ],
)
def test_format_iso_time_strings(value, date_format, expected):
    result, _ = format_timestamps(
        [(value, value)], ["clock", "unchanged"], {"clock": date_format}
    )
    assert list(result) == [[expected, value]]


def test_format_time_strings_from_sqlite_in_csv():
    with closing(sqlite3.connect(":memory:")) as db:
        rows = db.execute(
            "SELECT time('09:05:30') AS clock, time('13:20:45') AS afternoon"
        )
        headers = [description[0] for description in rows.description]
        output = format_output(
            rows,
            headers,
            "csv",
            preprocessors=(format_timestamps,),
            column_date_formats={"clock": "%H:%M", "afternoon": "%H:%M"},
        )
        assert list(output) == ["clock,afternoon", "09:05,13:20"]
