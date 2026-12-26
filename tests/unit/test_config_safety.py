"""Tests for unreadable/odd config handling and backup placement."""

import importlib.util
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from mcp_cursor_allowlist import cli_config
from mcp_cursor_allowlist import config as app_config

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "update_cursor_config.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("update_cursor_config", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_read_cli_config_rejects_non_object(tmp_path):
    path = tmp_path / "cli-config.json"
    path.write_text("[1, 2]", encoding="utf-8")
    with patch.object(cli_config, "get_cli_config_path", return_value=path):
        with pytest.raises(cli_config.CLIConfigError):
            cli_config.read_cli_config()


def test_write_cli_config_overwrites_existing_without_stray_files(tmp_path):
    path = tmp_path / ".cursor" / "cli-config.json"
    with patch.object(cli_config, "get_cli_config_path", return_value=path):
        cli_config.write_cli_config({"a": 1})
        cli_config.write_cli_config({"a": 2})
    assert json.loads(path.read_text(encoding="utf-8")) == {"a": 2}
    assert [p.name for p in path.parent.iterdir()] == ["cli-config.json"]


def test_create_backup_is_unique_and_in_system_temp(tmp_path):
    src = tmp_path / "cli-config.json"
    src.write_text("{}", encoding="utf-8")
    first = cli_config.create_backup(src)
    second = cli_config.create_backup(src)
    try:
        assert first != second
        assert first.parent == Path(tempfile.gettempdir())
        assert first.read_text(encoding="utf-8") == "{}"
    finally:
        first.unlink()
        second.unlink()


def test_load_config_non_object_falls_back_to_defaults(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text("[]", encoding="utf-8")
    with patch.object(app_config, "get_config_path", return_value=path):
        assert app_config.load_config() == app_config.get_default_config()


def test_update_script_preserves_unreadable_config(tmp_path, capsys):
    script = _load_script()
    bad = tmp_path / "mcp.json"
    bad.write_text("{not json", encoding="utf-8")
    with patch.object(script, "find_cursor_config_path", return_value=bad):
        script.update_cursor_config("python", "proj")
    out = capsys.readouterr().out
    assert "a copy was saved to" in out
    saved = Path(out.split("a copy was saved to ")[1].splitlines()[0].strip())
    try:
        assert saved.read_text(encoding="utf-8") == "{not json"
        assert saved.parent == Path(tempfile.gettempdir())
    finally:
        saved.unlink()
    assert "mcp-cursor-allowlist" in json.loads(bad.read_text(encoding="utf-8"))["mcpServers"]


def test_write_cli_config_failed_swap_keeps_existing_config(tmp_path):
    path = tmp_path / "cli-config.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    with patch.object(cli_config, "get_cli_config_path", return_value=path):
        with patch.object(cli_config.os, "replace", side_effect=OSError("boom")):
            with pytest.raises(cli_config.CLIConfigError):
                cli_config.write_cli_config({"a": 2})
    assert json.loads(path.read_text(encoding="utf-8")) == {"a": 1}


def test_create_backup_removes_empty_file_when_copy_fails(tmp_path):
    config = tmp_path / "cli-config.json"
    config.write_text("{}", encoding="utf-8")
    tmp = tmp_path / "systmp"
    tmp.mkdir()
    with (
        patch.object(tempfile, "gettempdir", return_value=str(tmp)),
        patch.object(cli_config.shutil, "copyfile", side_effect=OSError("disk full")),
    ):
        assert cli_config.create_backup(config) is None
    assert list(tmp.iterdir()) == []
