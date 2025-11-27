import json
import sqlite3
import os
import logging
import requests
import socket
import shutil
import ipaddress
from urllib.parse import urlparse
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load secrets from environment variables. Avoid hardcoding sensitive values.
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
JWT_SECRET = os.environ.get("JWT_SECRET")

# Setup basic logging without exposing secrets
logger = logging.getLogger("inputs")
logger.setLevel(logging.INFO)


def is_safe_username(username: str) -> bool:
    """Allow only safe usernames (alphanumeric and limited punctuation)"""
    if not username:
        return False
    # Allow letters, numbers, underscore, dash and dot
    import re

    return bool(re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", username))


def get_user_by_name(username):
    if not is_safe_username(username):
        return []

    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    # Use parameterized queries to prevent SQL injection
    query = "SELECT id, name, email FROM users WHERE name = ?"
    logger.info("Executing parameterized query for user lookup")

    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def is_private_address(hostname: str) -> bool:
    try:
        ip = socket.gethostbyname(hostname)
        addr = ipaddress.ip_address(ip)
        return addr.is_private or addr.is_loopback or addr.is_link_local
    except Exception:
        return False


def fetch_remote_resource(url: str) -> str:
    # Validate URL
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("Invalid URL scheme")
        hostname = parsed.hostname
        if is_private_address(hostname):
            raise ValueError("Access to private IP ranges is forbidden")
    except Exception as e:
        logger.warning("Blocked remote fetch: %s", e)
        raise

    # Use a small timeout and do not follow redirects automatically
    res = requests.get(url, timeout=5, allow_redirects=False)
    res.raise_for_status()
    return res.text


def sanitize_backup_path(filename: str) -> str:
    """Sanitize filename to avoid path traversal or shell injection.

    Only allow basenames with alphanumeric/underscore/dash/dot characters.
    """
    from pathlib import Path
    import re

    base = Path(filename).name
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", base):
        raise ValueError("Invalid filename for backup")
    return base


def run_backup(filename: str) -> str:
    base = sanitize_backup_path(filename)
    backup_dir = os.path.abspath("backups")
    os.makedirs(backup_dir, exist_ok=True)
    src_path = os.path.abspath(base)
    # Ensure the source path exists and is within the current working directory
    if not src_path.startswith(os.getcwd()):
        raise ValueError("Invalid source path")

    # Create a safe archive using shutil
    archive_base = os.path.join(backup_dir, "backup")
    archive_file = shutil.make_archive(archive_base, "gztar", root_dir=os.getcwd(), base_dir=base)
    logger.info("Created backup archive: %s", archive_file)
    return archive_file


def load_config(config_str: str) -> dict:
    # Accept only JSON formatted configs to avoid code execution
    try:
        return json.loads(config_str)
    except json.JSONDecodeError:
        logger.warning("Received invalid JSON for config")
        raise


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    users = get_user_by_name(username)
    return jsonify({"data": users})


@app.route("/fetch", methods=["POST"])
def fetch_route():
    url = request.json.get("url")
    if not url:
        return jsonify({"error": "Missing url"}), 400
    try:
        content = fetch_remote_resource(url)
    except Exception as e:
        logger.warning("Fetch failed: %s", e)
        return jsonify({"error": str(e)}), 400
    return jsonify({"data": content})


@app.route("/backup", methods=["POST"])
def backup_route():
    filename = request.json.get("filename")
    if not filename:
        return jsonify({"error": "Missing filename"}), 400
    try:
        archive = run_backup(filename)
    except Exception as e:
        logger.warning("Backup failed: %s", e)
        return jsonify({"error": str(e)}), 400
    return jsonify({"status": "ok", "archive": archive})


@app.route("/config", methods=["POST"])
def config_route():
    try:
        cfg = load_config(request.data.decode())
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(cfg)


if __name__ == "__main__":
    # Do not enable debug mode unless explicitly allowed via environment
    debug_mode = bool(os.environ.get("FLASK_DEBUG", "0") in ("1", "true", "True"))
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=debug_mode)
import json
import sqlite3
import requests
from flask import Flask, request

app = Flask(__name__)

THIRD_PARTY_API_KEY = "sk_live_1234567890abcdef"

DB_PASSWORD = "password123"

JWT_SECRET = "my_jwt_secret_key"


def get_user_by_name(username):
    conn = sqlite3.connect(f"user.db")
    cursor = conn.cursor()
    query = f"SELECT id, name, email FROM users WHERE name = '{username}'"
    print("Executing:", query)

    cursor.execute(query)
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    res = requests.get(url)
    return res.text


def run_backup(filename):
    import os
    os.system(f"tar -czf backup.tar.gz {filename}")


def load_config(config_str):
    try:
        return json.loads(config_str)
    except Exception:
        return eval(config_str)


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    return {"data": get_user_by_name(username)}


@app.route("/fetch", methods=["POST"])
def fetch_route():
    url = request.json["url"]
    return {"data": fetch_remote_resource(url)}


@app.route("/backup", methods=["POST"])
def backup_route():
    filename = request.json["filename"]
    run_backup(filename)
    return {"status": "ok"}


@app.route("/config", methods=["POST"])
def config_route():
    cfg = load_config(request.data.decode())
    return cfg


if __name__ == "__main__":
    app.run(debug=True)
