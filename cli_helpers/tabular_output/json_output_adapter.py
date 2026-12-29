# -*- coding: utf-8 -*-
"""A JSON data output adapter"""

import json
from decimal import Decimal
from itertools import chain
from math import isfinite

from cli_helpers import utils

from .preprocessors import bytes_to_string

supported_formats = ("jsonl", "jsonl_escaped")
preprocessors = (bytes_to_string,)


class CustomEncoder(json.JSONEncoder):
    def default(self, o):
        # Database drivers return values such as datetimes and UUIDs that
        # JSON can't represent: write them as strings, like the other
        # output formats do.
        return str(utils.bytes_to_string(o))


def _encode_key(key):
    if isinstance(key, str):
        return key
    return (
        json.dumps(key).strip('"')
        if key is None or isinstance(key, (bool, int, float))
        else str(key)
    )


def _unique_keys(headers):
    """Number repeated column names, since a JSON object would keep only the
    last value: a second "id" becomes "id_1"."""
    names = [_encode_key(header) for header in headers]
    reserved = set(names)
    next_suffix = {}
    keys = []
    for name in names:
        key = name
        suffix = next_suffix.get(name, 0)
        if suffix:
            # Leave original column names available even if they come later.
            while f"{name}_{suffix}" in reserved:
                suffix += 1
            key = f"{name}_{suffix}"
        next_suffix[name] = suffix + 1
        keys.append(key)
    return keys


def _encode_object(keys, values, encoder):
    return (
        "{"
        + ",".join(
            encoder.encode(k) + ":" + _encode_value(v, encoder)
            for k, v in zip(keys, values, strict=True)
        )
        + "}"
    )


def _encode_value(value, encoder):
    """Encode a value as JSON without losing Decimal precision or writing
    NaN/Infinity, which are not valid JSON."""
    if isinstance(value, Decimal):
        # Decimal text such as 1E+3 is a valid JSON number.
        return str(value) if value.is_finite() else "null"
    if isinstance(value, float) and not isfinite(value):
        return "null"
    if isinstance(value, dict):
        # Different keys (e.g. 1 and "1") can have the same JSON name.
        return _encode_object(_unique_keys(value), value.values(), encoder)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_encode_value(v, encoder) for v in value) + "]"
    return encoder.encode(value)


def adapter(data, headers, table_format="jsonl", **_kwargs):
    """Wrap the formatting inside a function for TabularOutputFormatter."""
    if table_format == "jsonl":
        ensure_ascii = False
    elif table_format == "jsonl_escaped":
        ensure_ascii = True
    else:
        raise ValueError("Invalid table_format specified.")

    encoder = CustomEncoder(separators=(",", ":"), ensure_ascii=ensure_ascii)
    keys = _unique_keys(headers)
    for row in chain(data):
        yield _encode_object(keys, row, encoder)
