import json
import os
import re
import tarfile
import sqlite3
import socket
import ipaddress
import logging
from urllib.parse import urlparse

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load secrets from environment variables (do NOT hardcode secrets in source)
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
JWT_SECRET = os.environ.get("JWT_SECRET")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple username validation regex (alphanumeric + common allowed chars)
USERNAME_RE = re.compile(r"^[\w\-\._@]{1,64}$")

# Helper to check if an IP is private/reserved
def _is_private_ip(hostname):
    try:
        addr_info = socket.getaddrinfo(hostname, None)
        for family, _, _, _, sockaddr in addr_info:
            ip = sockaddr[0]
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved or ip_obj.is_multicast:
                return True
    except Exception:
        # If we cannot resolve, be conservative and treat as private/unsafe
        return True
    return False

def get_user_by_name(username):
    """Fetch user rows securely using parameterized queries and input validation."""
    if not username or not USERNAME_RE.match(username):
        raise ValueError("Invalid username")

    db_path = os.environ.get("USER_DB_PATH", "user.db")
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        query = "SELECT id, name, email FROM users WHERE name = ?"
        logger.debug("Executing parameterized query: %s", query)
        cursor.execute(query, (username,))
        return cursor.fetchall()


def fetch_remote_resource(url):
    """Fetch a remote resource with URL validation and timeout to prevent SSRF/DoS.

    Only http and https are allowed and private IPs are blocked.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Only http/https URLs with valid hostnames are allowed")

    hostname = parsed.hostname
    if _is_private_ip(hostname):
        raise ValueError("Access to private or loopback addresses is prohibited")

    try:
        res = requests.get(url, timeout=5)
        res.raise_for_status()
        return res.text
    except requests.RequestException as e:
        logger.error("Error fetching remote resource: %s", e)
        raise


def run_backup(filename):
    """Create a tar.gz archive of the provided filename using Python's tarfile safely."""
    # Only allow basenames to prevent directory traversal/absolute paths
    basename = os.path.basename(filename)
    if basename != filename or ".." in filename:
        raise ValueError("Invalid filename")

    if not os.path.exists(basename):
        raise FileNotFoundError("File does not exist")

    with tarfile.open('backup.tar.gz', 'w:gz') as tar:
        tar.add(basename)


def load_config(config_str):
    """Safely parse configuration only as JSON. Do not use eval()."""
    return json.loads(config_str)


@app.route('/user', methods=['GET'])
def user_route():
    username = request.args.get('username', '')
    try:
        users = get_user_by_name(username)
        return jsonify({'data': users})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/fetch', methods=['POST'])
def fetch_route():
    data = request.get_json(silent=True)
    if not data or 'url' not in data:
        return jsonify({'error': 'Missing url parameter'}), 400
    url = data['url']
    try:
        content = fetch_remote_resource(url)
        return jsonify({'data': content})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/backup', methods=['POST'])
def backup_route():
    data = request.get_json(silent=True)
    if not data or 'filename' not in data:
        return jsonify({'error': 'Missing filename parameter'}), 400
    filename = data['filename']
    try:
        run_backup(filename)
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route("/config", methods=["POST"])
def config_route():
    cfg_str = request.data.decode()
    try:
        cfg = load_config(cfg_str)
        return jsonify(cfg)
    except Exception as e:
        return jsonify({'error': str(e)}), 400


if __name__ == "__main__":
    # Don't enable debug mode by default in production
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = int(os.environ.get('FLASK_PORT', '5000'))
    app.run(host=host, port=port, debug=debug)
