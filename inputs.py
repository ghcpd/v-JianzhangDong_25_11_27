import json
import os
import sqlite3
import tarfile
import ipaddress
from pathlib import Path
from urllib.parse import urlparse

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Secrets are sourced from environment variables to avoid hardcoding sensitive data
THIRD_PARTY_API_KEY = os.getenv("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.getenv("DB_PASSWORD")
JWT_SECRET = os.getenv("JWT_SECRET")


def get_user_by_name(username):
    """Fetch user by name using parameterized queries to prevent SQL injection."""
    db_path = os.getenv("DATABASE_PATH", "user.db")
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email FROM users WHERE name = ?", (username,))
        return cursor.fetchall()


def _is_private_host(host: str) -> bool:
    """Return True if host represents a loopback or private network address."""
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local
    except ValueError:
        # Not an IP literal; basic guard for localhost-like hostnames
        return host.lower() in {"localhost", "ip6-localhost"}


def fetch_remote_resource(url):
    """Safely fetch a remote resource with basic SSRF protections and timeouts."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Unsupported URL scheme")
    if not parsed.netloc:
        raise ValueError("Invalid URL host")

    host = parsed.hostname or ""
    if _is_private_host(host):
        raise ValueError("Access to private or loopback addresses is not allowed")

    # Use a sane timeout to avoid hanging
    res = requests.get(url, timeout=5)
    res.raise_for_status()
    return res.text


def run_backup(filename, backup_name="backup.tar.gz"):
    """Create a tar.gz archive safely without shell execution.

    - Only relative paths allowed
    - Prevents directory traversal
    - Raises ValueError on invalid input
    """
    path = Path(filename)
    if path.is_absolute():
        raise ValueError("Absolute paths are not allowed")
    if ".." in path.parts:
        raise ValueError("Path traversal detected")
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filename}")

    with tarfile.open(backup_name, "w:gz") as tar:
        tar.add(path, arcname=path.name)


def load_config(config_str):
    """Load configuration from JSON only; disallow dynamic code execution."""
    try:
        return json.loads(config_str)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}")


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    try:
        return jsonify({"data": get_user_by_name(username)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/fetch", methods=["POST"])
def fetch_route():
    url = request.json.get("url") if request.is_json else None
    if not url:
        return jsonify({"error": "Missing 'url'"}), 400
    try:
        return jsonify({"data": fetch_remote_resource(url)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/backup", methods=["POST"])
def backup_route():
    filename = request.json.get("filename") if request.is_json else None
    if not filename:
        return jsonify({"error": "Missing 'filename'"}), 400
    try:
        run_backup(filename)
        return jsonify({"status": "ok"})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/config", methods=["POST"])
def config_route():
    try:
        cfg = load_config(request.data.decode())
        return jsonify(cfg)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in {"1", "true", "yes"}
    app.run(debug=debug_mode)
