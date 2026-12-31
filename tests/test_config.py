# -*- coding: utf-8 -*-
"""Test the cli_helpers.config module."""

from __future__ import unicode_literals

import os
import subprocess
import sys
from unittest.mock import MagicMock

import pytest

from cli_helpers.compat import MAC, WIN, text_type
from cli_helpers.config import (
    Config,
    DefaultConfigValidationError,
    _pathify,
    get_system_config_dirs,
    get_user_config_dir,
)

from .utils import with_temp_dir

APP_NAME, APP_AUTHOR = "Test", "Acme"
TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "config_data")
DEFAULT_CONFIG = {
    "section": {
        "test_boolean_default": "True",
        "test_string_file": "~/myfile",
        "test_option": "foobar✔",
    },
    "section2": {},
}
DEFAULT_VALID_CONFIG = {
    "section": {
        "test_boolean_default": True,
        "test_string_file": "~/myfile",
        "test_option": "foobar✔",
    },
    "section2": {},
}


def _mocked_user_config(temp_dir, *args, **kwargs):
    config = Config(*args, **kwargs)
    config.user_config_file = MagicMock(
        return_value=os.path.join(temp_dir, config.filename)
    )
    return config


def test_import_warns():
    """Importing config emits a warning visible with default filters."""
    result = subprocess.run(
        [sys.executable, "-Wdefault", "-c", "import cli_helpers.config"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert (
        "UserWarning: Deprecated cli_helpers.config has been imported." in result.stderr
    )
    assert "<string>:1:" in result.stderr


def test_user_config_dir():
    """Test that the config directory is a string with the app name in it."""
    if "XDG_CONFIG_HOME" in os.environ:
        del os.environ["XDG_CONFIG_HOME"]
    config_dir = get_user_config_dir(APP_NAME, APP_AUTHOR)
    assert isinstance(config_dir, text_type)
    assert config_dir.endswith(APP_NAME) or config_dir.endswith(_pathify(APP_NAME))


def test_sys_config_dirs():
    """Test that the sys config directories are returned correctly."""
    if "XDG_CONFIG_DIRS" in os.environ:
        del os.environ["XDG_CONFIG_DIRS"]
    config_dirs = get_system_config_dirs(APP_NAME, APP_AUTHOR)
    assert isinstance(config_dirs, list)
    assert config_dirs[0].endswith(APP_NAME) or config_dirs[0].endswith(
        _pathify(APP_NAME)
    )


@pytest.mark.skipif(WIN, reason="Windows does not use XDG directories")
def test_config_dirs_with_empty_xdg_variables(monkeypatch):
    """Test that empty XDG variables are treated like unset ones."""
    monkeypatch.setenv("XDG_CONFIG_HOME", "")
    monkeypatch.setenv("XDG_CONFIG_DIRS", "")
    assert get_user_config_dir("My App", APP_AUTHOR) == os.path.expanduser(
        "~/.config/my-app"
    )
    assert get_system_config_dirs("My App", APP_AUTHOR) == ["/etc/xdg/my-app"]


@pytest.mark.skipif(not WIN, reason="requires Windows")
def test_windows_user_config_dir_no_roaming():
    """Test that Windows returns the user config directory without roaming."""
    config_dir = get_user_config_dir(APP_NAME, APP_AUTHOR, roaming=False)
    assert isinstance(config_dir, text_type)
    assert config_dir.endswith(APP_NAME)
    assert "Local" in config_dir


@pytest.mark.skipif(not MAC, reason="requires macOS")
def test_mac_user_config_dir_no_xdg():
    """Test that macOS returns the user config directory without XDG."""
    config_dir = get_user_config_dir(APP_NAME, APP_AUTHOR, force_xdg=False)
    assert isinstance(config_dir, text_type)
    assert config_dir.endswith(APP_NAME)
    assert "Library" in config_dir


@pytest.mark.skipif(not MAC, reason="requires macOS")
def test_mac_system_config_dirs_no_xdg():
    """Test that macOS returns the system config directories without XDG."""
    config_dirs = get_system_config_dirs(APP_NAME, APP_AUTHOR, force_xdg=False)
    assert isinstance(config_dirs, list)
    assert config_dirs[0].endswith(APP_NAME)
    assert "Library" in config_dirs[0]


def test_config_reading_raise_errors():
    """Test that instantiating Config will raise errors when appropriate."""
    with pytest.raises(ValueError):
        Config(APP_NAME, APP_AUTHOR, "test_config", write_default=True)

    with pytest.raises(ValueError):
        Config(APP_NAME, APP_AUTHOR, "test_config", validate=True)

    with pytest.raises(TypeError):
        Config(APP_NAME, APP_AUTHOR, "test_config", default=b"test")


def test_config_user_file():
    """Test that the Config user_config_file is appropriate."""
    config = Config(APP_NAME, APP_AUTHOR, "test_config")
    assert get_user_config_dir(APP_NAME, APP_AUTHOR) in config.user_config_file()


def test_config_reading_default_dict():
    """Test that the Config constructor will read in defaults from a dict."""
    default = {"main": {"foo": "bar"}}
    config = Config(APP_NAME, APP_AUTHOR, "test_config", default=default)
    assert config.data == default


def test_config_reading_no_default():
    """Test that the Config constructor will work without any defaults."""
    config = Config(APP_NAME, APP_AUTHOR, "test_config")
    assert config.data == {}


def test_config_reading_default_file():
    """Test that the Config will work with a default file."""
    config = Config(
        APP_NAME,
        APP_AUTHOR,
        "test_config",
        default=os.path.join(TEST_DATA_DIR, "configrc"),
    )
    config.read_default_config()
    assert config.data == DEFAULT_CONFIG


def _write_config(path, text):
    with open(path, "w", encoding="utf8") as f:
        f.write(text)
    return path


@pytest.mark.parametrize("default_as_file", [True, False])
def test_config_files_are_merged(tmp_path, default_as_file):
    """Test that a file only overrides the settings that it contains."""
    default = {
        "main": {"color": "red", "size": "1", "nested": {"a": "1", "b": "2"}},
        "other": {"x": "1"},
    }
    if default_as_file:
        default = _write_config(
            str(tmp_path / "defaults"),
            "[main]\ncolor = red\nsize = 1\n[[nested]]\na = 1\nb = 2\n[other]\nx = 1\n",
        )
    system = _write_config(
        str(tmp_path / "system"), "[main]\nsize = 2\n[[nested]]\nb = 3\n"
    )
    user = _write_config(str(tmp_path / "user"), "[main]\ncolor = blue\n[new]\ny = 1\n")

    config = Config(APP_NAME, APP_AUTHOR, "test_config", default=default)
    config.all_config_files = MagicMock(return_value=[system, user])
    assert config.read() is True
    assert config.data == {
        "main": {"color": "blue", "size": "2", "nested": {"a": "1", "b": "3"}},
        "other": {"x": "1"},
        "new": {"y": "1"},
    }


@with_temp_dir
def test_write_default_config_after_user_config(temp_dir=None):
    """Test that user settings don't end up in the default config."""
    default_file = os.path.join(TEST_DATA_DIR, "configrc")
    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, "test_config", default=default_file
    )
    _write_config(config.user_config_file(), "[section]\ntest_option = foo\n")
    config.read()
    assert config["section"]["test_option"] == "foo"
    assert config["section"]["test_string_file"] == "~/myfile"

    config.write_default_config(overwrite=True)
    config.read()
    assert config.data == DEFAULT_CONFIG


def test_config_reading_configspec():
    """Test that the Config default file will work with a configspec."""
    config = Config(
        APP_NAME,
        APP_AUTHOR,
        "test_config",
        validate=True,
        default=os.path.join(TEST_DATA_DIR, "configspecrc"),
    )
    config.read_default_config()
    assert config.data == DEFAULT_VALID_CONFIG


def test_config_reading_configspec_with_error():
    """Test that reading an invalid configspec raises and exception."""
    with pytest.raises(DefaultConfigValidationError):
        config = Config(
            APP_NAME,
            APP_AUTHOR,
            "test_config",
            validate=True,
            default=os.path.join(TEST_DATA_DIR, "invalid_configspecrc"),
        )
        config.read_default_config()


@pytest.mark.parametrize(
    "configspec, location",
    [
        (["count = integer(default=x)"], 'key "count"'),
        (
            ["count = integer(default=x)", "[section]", "a = string(default=b)"],
            'key "count"',
        ),
        (["[section]", "count = integer(default=x)"], 'section [section], key "count"'),
        (
            [
                "[section]",
                "a = string(default=b)",
                "[[sub]]",
                "count = integer(default=x)",
            ],
            'section [section][sub], key "count"',
        ),
    ],
)
def test_config_reading_configspec_reports_error_location(
    tmp_path, configspec, location
):
    """Test that an invalid default is reported wherever it is in the configspec."""
    default = tmp_path / "configspecrc"
    default.write_text("\n".join(configspec), encoding="utf8")
    config = Config(
        APP_NAME, APP_AUTHOR, "test_config", validate=True, default=str(default)
    )

    with pytest.raises(DefaultConfigValidationError) as excinfo:
        config.read_default_config()
    assert str(excinfo.value) == location + ': the value "x" is of the wrong type.'


def test_config_reading_configspec_without_default(tmp_path):
    """Test that a top-level key without a default value is not an error."""
    default = tmp_path / "configspecrc"
    default.write_text("test_boolean = boolean()", encoding="utf8")
    config = Config(
        APP_NAME, APP_AUTHOR, "test_config", validate=True, default=str(default)
    )
    config.read_default_config()
    assert config.data == {}


@with_temp_dir
def test_write_and_read_default_config(temp_dir=None):
    config_file = "test_config"
    default_file = os.path.join(TEST_DATA_DIR, "configrc")
    temp_config_file = os.path.join(temp_dir, config_file)

    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file
    )
    config.read_default_config()
    config.write_default_config()

    user_config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file
    )
    user_config.read()
    assert temp_config_file in user_config.config_filenames
    assert user_config == config

    with open(temp_config_file) as f:
        contents = f.read()
    assert "# Test file comment" in contents
    assert "# Test section comment" in contents
    assert "# Test field comment" in contents
    assert "# Test field commented out" in contents


@with_temp_dir
def test_write_and_read_default_config_from_configspec(temp_dir=None):
    config_file = "test_config"
    default_file = os.path.join(TEST_DATA_DIR, "configspecrc")
    temp_config_file = os.path.join(temp_dir, config_file)

    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file, validate=True
    )
    config.read_default_config()
    config.write_default_config()

    user_config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file, validate=True
    )
    user_config.read()
    assert temp_config_file in user_config.config_filenames
    assert user_config == config

    with open(temp_config_file) as f:
        contents = f.read()
    assert "# Test file comment" in contents
    assert "# Test section comment" in contents
    assert "# Test field comment" in contents
    assert "# Test field commented out" in contents


@with_temp_dir
def test_overwrite_default_config_from_configspec(temp_dir=None):
    config_file = "test_config"
    default_file = os.path.join(TEST_DATA_DIR, "configspecrc")
    temp_config_file = os.path.join(temp_dir, config_file)

    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file, validate=True
    )
    config.read_default_config()
    config.write_default_config()

    with open(temp_config_file, "a") as f:
        f.write("--APPEND--")

    config.write_default_config()

    with open(temp_config_file) as f:
        assert "--APPEND--" in f.read()

    config.write_default_config(overwrite=True)

    with open(temp_config_file) as f:
        assert "--APPEND--" not in f.read()


def test_read_writes_default_config(tmp_path, monkeypatch):
    """Test that write_default creates the user config file on first read."""
    monkeypatch.setenv("APPDATA" if WIN else "XDG_CONFIG_HOME", str(tmp_path))
    config = Config(
        APP_NAME,
        APP_AUTHOR,
        "test_config",
        default=os.path.join(TEST_DATA_DIR, "configrc"),
        write_default=True,
    )
    user_config_file = config.user_config_file()
    assert user_config_file.startswith(str(tmp_path))
    assert not os.path.exists(os.path.dirname(user_config_file))

    config.read()
    assert config.data == DEFAULT_CONFIG
    with open(user_config_file, encoding="utf8") as f:
        assert "# Test file comment" in f.read()

    # An existing user config file is read, not replaced.
    config["section"]["test_option"] = "changed"
    config.write()
    config.read()
    assert config["section"]["test_option"] == "changed"


def test_read_does_not_write_default_config(tmp_path, monkeypatch):
    """Test that the user config file is only created with write_default."""
    monkeypatch.setenv("APPDATA" if WIN else "XDG_CONFIG_HOME", str(tmp_path))
    config = Config(
        APP_NAME,
        APP_AUTHOR,
        "test_config",
        default=os.path.join(TEST_DATA_DIR, "configrc"),
    )
    config.read()
    assert not os.path.exists(config.user_config_file())


def test_read_invalid_config_file():
    config_file = "invalid_configrc"

    config = _mocked_user_config(TEST_DATA_DIR, APP_NAME, APP_AUTHOR, config_file)
    config.read()
    assert "section" in config
    assert "test_string_file" in config["section"]
    assert "test_boolean_default" not in config["section"]
    assert "section2" in config


@with_temp_dir
def test_write_to_user_config(temp_dir=None):
    config_file = "test_config"
    default_file = os.path.join(TEST_DATA_DIR, "configrc")
    temp_config_file = os.path.join(temp_dir, config_file)

    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file
    )
    config.read_default_config()
    config.write_default_config()

    with open(temp_config_file) as f:
        assert "test_boolean_default = True" in f.read()

    config["section"]["test_boolean_default"] = False
    config.write()

    with open(temp_config_file) as f:
        assert "test_boolean_default = False" in f.read()


@with_temp_dir
def test_write_to_outfile(temp_dir=None):
    config_file = "test_config"
    outfile = os.path.join(temp_dir, "foo")
    default_file = os.path.join(TEST_DATA_DIR, "configrc")

    config = _mocked_user_config(
        temp_dir, APP_NAME, APP_AUTHOR, config_file, default=default_file
    )
    config.read_default_config()
    config.write_default_config()

    config["section"]["test_boolean_default"] = False
    config.write(outfile=outfile)

    with open(outfile) as f:
        assert "test_boolean_default = False" in f.read()
