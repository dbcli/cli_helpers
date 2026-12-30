# -*- coding: utf-8 -*-
"""Test CLI Helpers' utility functions and helpers."""

from __future__ import unicode_literals

import pytest

from cli_helpers import utils
from cli_helpers.compat import HAS_PYGMENTS, StringIO, Token

if HAS_PYGMENTS:
    from pygments.formatters import Terminal256Formatter, TerminalTrueColorFormatter
    from pygments.style import Style


def test_bytes_to_string_hexlify():
    """Test that bytes_to_string() hexlifies binary data."""
    assert utils.bytes_to_string(b"\xff") == "0xff"


def test_bytes_to_string_decode_bytes():
    """Test that bytes_to_string() decodes bytes."""
    assert utils.bytes_to_string(b"foobar") == "foobar"


def test_bytes_to_string_unprintable():
    """Test that bytes_to_string() hexlifies data that is valid unicode, but unprintable."""
    assert utils.bytes_to_string(b"\0") == "0x00"
    assert utils.bytes_to_string(b"\1") == "0x01"
    assert utils.bytes_to_string(b"a\0") == "0x6100"


def test_bytes_to_string_non_bytes():
    """Test that bytes_to_string() returns non-bytes untouched."""
    assert utils.bytes_to_string("abc") == "abc"
    assert utils.bytes_to_string(1) == 1


def test_to_string_bytes():
    """Test that to_string() converts bytes to a string."""
    assert utils.to_string(b"foo") == "foo"


def test_to_string_non_bytes():
    """Test that to_string() converts non-bytes to a string."""
    assert utils.to_string(1) == "1"
    assert utils.to_string(2.29) == "2.29"


def test_truncate_string():
    """Test string truncate preprocessor."""
    val = "x" * 100
    assert utils.truncate_string(val, 10) == "xxxxxxx..."

    val = "x " * 100
    assert utils.truncate_string(val, 10) == "x x x x..."

    val = "x" * 100
    assert utils.truncate_string(val) == "x" * 100

    val = ["x"] * 100
    val[20] = "\n"
    str_val = "".join(val)
    assert utils.truncate_string(str_val, 10, skip_multiline_string=True) == str_val


def test_truncate_string_when_ellipsis_cannot_fit_with_a_prefix():
    assert utils.truncate_string("abcdef", 0) == ""
    assert utils.truncate_string("abcdef", 1) == "a"
    assert utils.truncate_string("abcdef", 2) == "ab"
    assert utils.truncate_string("abcdef", 3) == "abc"
    assert utils.truncate_string("abcdef", 4) == "a..."
    assert utils.truncate_string("ab", 2) == "ab"


def test_truncate_string_ignores_escape_sequences():
    """Test that escape sequences don't count towards the width."""
    styled = "\x1b[38;5;10mabcdef\x1b[39m"
    assert utils.truncate_string(styled, 6) == styled


@pytest.mark.parametrize(
    "value",
    [
        "\x1b[1;31mlink\x1b[0m",
        "\x1b[38:2::255:0:0mlink\x1b[m",
        "\x1b]8;;https://example.com\x1b\\link\x1b]8;;\x1b\\",
        "\x1b]8;;https://example.com\x07link\x1b]8;;\x07",
    ],
)
def test_strip_ansi(value):
    assert utils.strip_ansi(value) == "link"
    assert utils.truncate_string(value, 4) == value


@pytest.mark.parametrize(
    "start, end",
    [
        ("\x1b[31m", "\x1b[0m"),
        ("\x1b]8;;https://example.com\x1b\\", "\x1b]8;;\x1b\\"),
    ],
)
def test_truncate_string_closes_styles_and_links_before_the_ellipsis(start, end):
    value = start + "abcdef" + end
    assert utils.truncate_string(value, 5) == start + "ab" + end + "..."
    assert utils.truncate_string(value, 2) == start + "ab" + end
    assert utils.truncate_string(value, 0) == ""


def test_intlen_with_decimal():
    """Test that intlen() counts correctly with a decimal place."""
    assert utils.intlen("11.1") == 2
    assert utils.intlen("1.1") == 1


def test_intlen_without_decimal():
    """Test that intlen() counts correctly without a decimal place."""
    assert utils.intlen("11") == 2


def test_filter_dict_by_key():
    """Test that filter_dict_by_key() filter unwanted items."""
    keys = ("foo", "bar")
    d = {"foo": 1, "foobar": 2}
    fd = utils.filter_dict_by_key(d, keys)
    assert len(fd) == 1
    assert all([k in keys for k in fd])


def test_version_as_tuple_01():
    """Test version_as_tuple() in the usual case."""
    assert utils.version_as_tuple('0.10.0') == (0, 10, 0)


def test_version_as_tuple_02():
    """Test version_as_tuple() with leading v."""
    assert utils.version_as_tuple('v0.10.0') == (0, 10, 0)


def test_version_as_tuple_03():
    """Test version_as_tuple() trailing padding."""
    assert utils.version_as_tuple('0.10') == (0, 10, 0)


def test_version_as_tuple_04():
    """Test version_as_tuple() stripping rc suffixes."""
    assert utils.version_as_tuple('0.10.0rc1') == (0, 10, 0)


def test_version_as_tuple_05():
    """Test version_as_tuple() deleting post1 elements."""
    assert utils.version_as_tuple('0.10.0.post1') == (0, 10, 0)


@pytest.mark.skipif(not HAS_PYGMENTS, reason="requires the Pygments library")
@pytest.mark.parametrize("colorterm", ("", "truecolor"))
@pytest.mark.parametrize(
    "token",
    (
        Token.Output.Header,
        Token.Output.OddRow,
        Token.Output.EvenRow,
        Token.Output.EvenRow.Child,
    ),
)
@pytest.mark.parametrize(
    "field", ("", "x", "axbx", "日本語", "\n", "a\n\nb\n", "\x1b[1mbold\x1b[0m", " \t ")
)
def test_style_field_matches_pygments(monkeypatch, colorterm, token, field):
    """Test that style_field() writes the same text as the Pygments formatter."""

    class CliStyle(Style):
        default_style = ""
        styles = {
            Token.Output.Header: "bold #00ff5f",
            Token.Output.OddRow: "",
            Token.Output.EvenRow: "bg:#222222 italic #0f0",
        }

    monkeypatch.setenv("COLORTERM", colorterm)
    formatter = TerminalTrueColorFormatter if colorterm else Terminal256Formatter
    expected = StringIO()
    formatter(style=CliStyle).format(((token, field),), expected)

    # The second call uses the cached escape codes.
    assert utils.style_field(token, field, CliStyle) == expected.getvalue()
    assert utils.style_field(token, field, CliStyle) == expected.getvalue()


@pytest.mark.skipif(not HAS_PYGMENTS, reason="requires the Pygments library")
def test_style_field_runs_pygments_once_per_token(monkeypatch):
    """Test that style_field() doesn't run the Pygments formatter for every value."""

    class CliStyle(Style):
        default_style = ""
        styles = {Token.Output.Null: "#808080"}

    calls = []
    original = Terminal256Formatter.format_unencoded

    def format_unencoded(self, tokensource, outfile):
        calls.append(tokensource)
        return original(self, tokensource, outfile)

    monkeypatch.setattr(Terminal256Formatter, "format_unencoded", format_unencoded)
    styled = {
        utils.style_field(Token.Output.Null, "<null>", CliStyle) for _ in range(100)
    }
    assert len(styled) == 1
    assert len(calls) == 1
