# -*- coding: utf-8 -*-
"""A delimited data output adapter (e.g. CSV, TSV)."""

from __future__ import unicode_literals

from cli_helpers.compat import csv
from cli_helpers.utils import filter_dict_by_key

from .preprocessors import bytes_to_string, override_missing_value

supported_formats = ("csv", "csv-tab", "csv-noheader", "csv-tab-noheader")
preprocessors = (override_missing_value, bytes_to_string)


class linewriter(object):
    def __init__(self):
        self.reset()

    def reset(self):
        self.line = None

    def write(self, d):
        self.line = d


def adapter(data, headers, table_format="csv", skip_header=False, **kwargs):
    """Wrap the formatting inside a function for TabularOutputFormatter."""
    keys = (
        "dialect",
        "delimiter",
        "doublequote",
        "escapechar",
        "quotechar",
        "quoting",
        "skipinitialspace",
        "strict",
    )
    if table_format in ("csv", "csv-noheader"):
        delimiter = ","
    elif table_format in ("csv-tab", "csv-tab-noheader"):
        delimiter = "\t"
    else:
        raise ValueError("Invalid table_format specified.")

    ckwargs = {"delimiter": delimiter, "lineterminator": ""}
    ckwargs.update(filter_dict_by_key(kwargs, keys))

    line_writer = linewriter()
    writer = csv.writer(line_writer, **ckwargs)

    if "noheader" not in table_format and not kwargs.get("skip_header"):
        writer.writerow(headers)
        yield line_writer.line
    
    for row in data:
        line_writer.reset()
        writer.writerow(row)
        yield line_writer.line
