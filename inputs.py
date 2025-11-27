import os
import json
import sqlite3
import requests
import tarfile
import logging
import re
import ipaddress
import socket
import ast
from urllib.parse import urlparse
from flask import Flask, request, jsonify, abort

app = Flask(__name__)

# Load sensitive configuration from environment variables (no hardcoded secrets)
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
JWT_SECRET = os.environ.get("JWT_SECRET")

# Basic logger configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set Flask secret key securely
if JWT_SECRET:
    app.config["SECRET_KEY"] = JWT_SECRET

# Constants
DB_PATH = os.environ.get("DB_PATH", "user.db")
BACKUP_DIR = os.environ.get("BACKUP_DIR", "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

# Input validation
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
URL_SCHEMES = {"http", "https"}


def _is_private_host(hostname):
    try:
        addresses = socket.getaddrinfo(hostname, None)
        for addr in addresses:
            ip = addr[4][0]
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved:
                return True
        return False
    except Exception:
        # If DNS resolution fails, be conservative and treat as private
        return True


def get_user_by_name(username):
    if not username or not USERNAME_RE.match(username):
        raise ValueError("Invalid username")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Use parameterized queries to prevent SQL injection
    query = "SELECT id, name, email FROM users WHERE name = ?"
    logger.debug("Executing parameterized query for user")

    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    parsed = urlparse(url)
    if parsed.scheme not in URL_SCHEMES:
        raise ValueError("Only http/https URLs are allowed")
    # Prevent SSRF by restricting private IPs
    if _is_private_host(parsed.hostname):
        raise ValueError("Hostname resolves to a private or loopback IP")

    # Use a timeout and verify TLS by default
    res = requests.get(url, timeout=5, allow_redirects=True)
    res.raise_for_status()
    return res.text


def run_backup(filename):
    # Allow only basenames and create backups in a safe directory
    basename = os.path.basename(filename)
    if ".." in basename or basename.startswith("/") or basename.startswith("\\"):
        raise ValueError("Invalid filename")

    target_path = os.path.join(BACKUP_DIR, basename)
    if not os.path.exists(target_path):
        # If the given file is in current dir as passed, ensure it exists
        raise FileNotFoundError("File does not exist")

    archive_name = os.path.join(BACKUP_DIR, f"{basename}.tar.gz")
    with tarfile.open(archive_name, "w:gz") as tar:
        # Add file to archive by absolute path to avoid path traversal
        tar.add(target_path, arcname=basename)


def load_config(config_str):
    # Only accept JSON; fall back to safe literal parsing (no eval)
    try:
        return json.loads(config_str)
    except json.JSONDecodeError:
        try:
            data = ast.literal_eval(config_str)
            if isinstance(data, dict):
                return data
            raise ValueError("Config must be a JSON object or Python dict literal")
        except Exception as e:
            raise ValueError("Failed to parse configuration") from e


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    try:
        users = get_user_by_name(username)
    except Exception:
        return jsonify({"error": "invalid username"}), 400
    return jsonify({"data": users})


@app.route("/fetch", methods=["POST"])
def fetch_route():
    data = request.get_json(silent=True)
    if not data or "url" not in data:
        return jsonify({"error": "missing url"}), 400

    url = data["url"]
    try:
        content = fetch_remote_resource(url)
    except Exception as e:
        logger.warning("Failed to fetch remote resource: %s", e)
        return jsonify({"error": "failed to fetch resource"}), 400

    return jsonify({"data": content})


@app.route("/backup", methods=["POST"])
def backup_route():
    data = request.get_json(silent=True)
    if not data or "filename" not in data:
        return jsonify({"error": "missing filename"}), 400

    filename = data["filename"]
    try:
        run_backup(filename)
    except Exception as e:
        logger.warning("Backup failed: %s", e)
        return jsonify({"error": "backup failed"}), 400

    return jsonify({"status": "ok"})


@app.route("/config", methods=["POST"])
def config_route():
    try:
        cfg = load_config(request.data.decode())
    except Exception as e:
        return jsonify({"error": "invalid config"}), 400
    return jsonify(cfg)


if __name__ == "__main__":
    # Don't enable debug mode in production unless explicitly requested
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug_mode)