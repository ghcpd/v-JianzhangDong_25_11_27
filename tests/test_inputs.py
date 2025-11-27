import sqlite3
from unittest import mock

import pytest

import inputs
from pathlib import Path


def test_sql_injection_prevented(monkeypatch):
    # Dummy cursor/connection to capture call signature
    class DummyCursor:
        def __init__(self):
            self.calls = []

        def execute(self, *args, **kwargs):
            self.calls.append((args, kwargs))
            return None

        def fetchall(self):
            return []

    class DummyConn:
        def __init__(self):
            self.cursor_obj = DummyCursor()

        def cursor(self):
            return self.cursor_obj

        def close(self):
            return None

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    dummy_conn = DummyConn()
    monkeypatch.setattr(sqlite3, "connect", lambda *args, **kwargs: dummy_conn)

    # Attempt classic tautology injection
    results = inputs.get_user_by_name("alice' OR '1'='1")
    assert results == []

    # Secure behavior: execute called with SQL + params tuple
    assert dummy_conn.cursor_obj.calls, "execute was not called"
    args, kwargs = dummy_conn.cursor_obj.calls[0]
    # Expect two positional args: SQL and parameters tuple
    assert len(args) == 2, "SQL injection detected: parameters not used"
    sql, params = args
    assert "?" in sql, "SQL should use parameter placeholder"
    assert params == ("alice' OR '1'='1",)


def test_no_vulnerable_patterns_in_inputs():
    text = Path(inputs.__file__).read_text()
    forbidden_substrings = [
        "os.system(",
        "eval(",
        "debug=True",
        "sk_live_",
        "password123",
        "my_jwt_secret_key",
        "SELECT id, name, email FROM users WHERE name = '{username}'",
    ]
    offenders = [s for s in forbidden_substrings if s in text]
    assert offenders == [], f"Found forbidden patterns in inputs.py: {offenders}"


def test_load_config_rejects_non_json():
    with pytest.raises(ValueError):
        inputs.load_config("__import__('os').name")


@mock.patch("requests.get")
def test_fetch_remote_resource_blocks_private(mock_get):
    # Should reject localhost before performing any network call
    with pytest.raises(ValueError):
        inputs.fetch_remote_resource("http://127.0.0.1")
    mock_get.assert_not_called()


def test_run_backup_blocks_path_traversal(tmp_path, monkeypatch):
    # Create a real file to backup
    safe_file = tmp_path / "data.txt"
    safe_file.write_text("hello")

    # Path traversal attempt
    with pytest.raises(ValueError):
        inputs.run_backup("../etc/passwd")

    # Valid backup succeeds and creates archive when invoked from the file's directory
    monkeypatch.chdir(tmp_path)
    backup_name = tmp_path / "backup.tar.gz"
    inputs.run_backup("data.txt", backup_name=str(backup_name))
    assert backup_name.exists()


if __name__ == "__main__":
    pytest.main(["-q"])
