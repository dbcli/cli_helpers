"""Test timestamp formats with values returned by database drivers."""

from datetime import date, datetime, time, timezone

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
