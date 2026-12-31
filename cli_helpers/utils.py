# -*- coding: utf-8 -*-
"""Various utility functions and helpers."""

from __future__ import annotations

import binascii
import os
import re
from collections.abc import Container, Hashable, Iterable, Iterator, Mapping, Sequence
from functools import lru_cache
from typing import TYPE_CHECKING, TypeVar, overload

from wcwidth import clip, strip_sequences

if TYPE_CHECKING:
    from pygments.style import Style
    from pygments.token import _TokenType

from cli_helpers.compat import (
    StringIO,
    Terminal256Formatter,
    TerminalTrueColorFormatter,
    coercible_to_binary_types,
    text_type,
)

_T = TypeVar("_T")
_K = TypeVar("_K", bound=Hashable)
_Binary = bytes | bytearray | memoryview


def materialize_rows(
    data: Iterable[Sequence[_T] | Iterator[_T]],
) -> list[Sequence[_T]]:
    """Keep rows available for multiple passes without copying reusable rows."""
    return [list(row) if isinstance(row, Iterator) else row for row in data]


@overload
def bytes_to_string(b: _Binary) -> str:
    pass


@overload
def bytes_to_string(b: _T) -> _T | str:
    pass


def bytes_to_string(b: object) -> object:
    """Convert bytes, a bytearray or a memoryview to a string.

    Hexlify bytes that can't be decoded.

    """
    if isinstance(b, coercible_to_binary_types):
        if isinstance(b, memoryview):
            b = b.tobytes()
        needs_hex = False
        try:
            result = b.decode("utf8")
            needs_hex = not result.isprintable()
        except UnicodeDecodeError:
            needs_hex = True
        if needs_hex:
            return "0x" + binascii.hexlify(b).decode("ascii")
        else:
            return result
    return b


@overload
def to_hex_if_bin(b: _Binary) -> str:
    pass


@overload
def to_hex_if_bin(b: _T) -> _T | str:
    pass


def to_hex_if_bin(b: object) -> object:
    """Convert binary values to hex and pass other values through."""
    if isinstance(b, coercible_to_binary_types):
        return "0x" + binascii.hexlify(bytes(b)).decode("ascii")
    return b


def to_string(value: object) -> str:
    """Convert *value* to a string."""
    if isinstance(value, coercible_to_binary_types):
        return bytes_to_string(value)
    else:
        return text_type(value)


def to_undecoded_string(value: object) -> str | None:
    """Convert *value* to an undecoded string, respecting Nones."""
    # preserve Nones so that
    # * this can run before override_missing_value when stringifying
    # * Nones are preserved in formats such as CSV
    if value is None:
        return None
    elif isinstance(value, coercible_to_binary_types):
        return to_hex_if_bin(value)
    else:
        return text_type(value)


def truncate_string(
    value: _T, max_width: int | None = None, skip_multiline_string: bool = True
) -> _T | str:
    """Truncate string values."""
    if skip_multiline_string and isinstance(value, text_type) and "\n" in value:
        return value
    if not isinstance(value, text_type) or max_width is None or len(value) <= max_width:
        return value

    plain = strip_ansi(value)
    if len(plain) <= max_width:
        return value

    suffix = "..." if max_width > 3 else ""
    limit = max(0, max_width - len(suffix))
    # A raw slice can split an escape sequence or leave a hyperlink open.
    prefix = clip(value, 0, limit) if plain != value else value[:limit]
    return prefix + suffix


def intlen(n: str) -> int:
    """Find the length of the integer part of a number *n*."""
    pos = n.find(".")
    return len(n) if pos < 0 else pos


def filter_dict_by_key(d: Mapping[_K, _T], keys: Container[_K]) -> dict[_K, _T]:
    """Filter the dict *d* to remove keys not in *keys*."""
    return {k: v for k, v in d.items() if k in keys}


def unique_items(seq: Iterable[_K]) -> list[_K]:
    """Return the unique items from iterable *seq* (in order)."""
    return list(dict.fromkeys(seq))


def strip_ansi(value: str) -> str:
    """Strip the terminal escape sequences from a string."""
    return strip_sequences(value)


def replace(s: str, replace: Iterable[tuple[str, str] | tuple[str, str, int]]) -> str:
    """Replace multiple values in a string"""
    for r in replace:
        s = s.replace(*r)
    return s


@lru_cache()
def _get_formatter(style: type[Style]) -> Terminal256Formatter[str]:
    if "truecolor" in os.getenv("COLORTERM", "").lower():
        return TerminalTrueColorFormatter(style=style)
    else:
        return Terminal256Formatter(style=style)


def _format_field(token: _TokenType, field: str, style: type[Style]) -> str:
    s = StringIO()
    _get_formatter(style).format(((token, field),), s)
    return s.getvalue()


@lru_cache()
def _get_escape_codes(token: _TokenType, style: type[Style]) -> tuple[str, str]:
    """Get the escape codes that *style* puts around a *token*."""
    before, _, after = _format_field(token, "x", style).partition("x")
    return before, after


def style_field(token: _TokenType, field: str, style: type[Style]) -> str:
    """Get the styled text for a *field* using *token* type."""
    # Pygments writes nothing for empty lines, and resets the style on newlines.
    if not field or "\n" in field:
        return _format_field(token, field, style)
    before, after = _get_escape_codes(token, style)
    return before + field + after


def filter_style_table(
    style: type[Style] | str | None, *relevant_styles: _TokenType | str | None
) -> dict[_TokenType, str]:
    """
    get a dictionary of styles for given tokens. Typical usage:

    filter_style_table(style, Token.Output.EvenRow, Token.Output.OddRow) == {
        Token.Output.EvenRow: "",
        Token.Output.OddRow: "",
    }
    """
    _styles_iter = ((key, val) for key, val in getattr(style, "styles", {}).items())
    _relevant_styles_iter = filter(lambda tpl: tpl[0] in relevant_styles, _styles_iter)
    return {key: val for key, val in _relevant_styles_iter}


@lru_cache()
def version_as_tuple(version: str) -> tuple[int, int, int]:
    try:
        list_s = [
            re.sub(r'(rc|alpha|beta|test|dev|post).*$', '', x)
            for x in version.split(".")
        ]
        list_s = [re.sub(r'[^\d]', '', x) for x in list_s]
        list_i = [int(x) for x in list_s if x]
        list_i.extend([0, 0, 0])
        return list_i[0], list_i[1], list_i[2]
    except ValueError:
        return (0, 0, 0)
