import json
import sqlite3
import requests
import os
import re
import subprocess
from flask import Flask, request, jsonify
from urllib.parse import urlparse

app = Flask(__name__)

# Load secrets from environment variables instead of hardcoding
THIRD_PARTY_API_KEY = os.getenv("THIRD_PARTY_API_KEY", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")

# Whitelist of allowed domains for SSRF protection
ALLOWED_DOMAINS = ["api.example.com", "trusted.service.com"]


def validate_username(username):
    """Validate username to prevent injection attacks"""
    if not username or len(username) > 50:
        return False
    # Allow only alphanumeric characters, underscores, and hyphens
    return bool(re.match(r'^[a-zA-Z0-9_-]+$', username))


def validate_filename(filename):
    """Validate filename to prevent path traversal and command injection"""
    if not filename or len(filename) > 255:
        return False
    # Prevent path traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return False
    # Allow only alphanumeric, dots, underscores, and hyphens
    return bool(re.match(r'^[a-zA-Z0-9._-]+$', filename))


def validate_url(url):
    """Validate URL to prevent SSRF attacks"""
    try:
        parsed = urlparse(url)
        # Only allow HTTP and HTTPS
        if parsed.scheme not in ['http', 'https']:
            return False
        # Check against whitelist
        if parsed.hostname not in ALLOWED_DOMAINS:
            return False
        return True
    except Exception:
        return False


def get_user_by_name(username):
    """Secure database query using parameterized statements"""
    if not validate_username(username):
        return []
    
    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    # Use parameterized query to prevent SQL injection
    query = "SELECT id, name, email FROM users WHERE name = ?"
    print("Executing parameterized query")
    
    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    """Fetch remote resource with SSRF protection"""
    if not validate_url(url):
        raise ValueError("Invalid or unauthorized URL")
    
    # Use timeout to prevent DoS
    res = requests.get(url, timeout=5)
    return res.text


def run_backup(filename):
    """Run backup with command injection protection"""
    if not validate_filename(filename):
        raise ValueError("Invalid filename")
    
    # Use subprocess with list arguments instead of shell=True
    try:
        subprocess.run(
            ["tar", "-czf", "backup.tar.gz", filename],
            check=True,
            capture_output=True,
            timeout=30
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Backup failed: {e}")


def load_config(config_str):
    """Load configuration safely without eval"""
    try:
        # Only use json.loads, never eval
        return json.loads(config_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON configuration: {e}")


@app.route("/user", methods=["GET"])
def user_route():
    """Get user by username with input validation"""
    try:
        username = request.args.get("username", "")
        if not username:
            return jsonify({"error": "Username is required"}), 400
        
        if not validate_username(username):
            return jsonify({"error": "Invalid username format"}), 400
        
        return jsonify({"data": get_user_by_name(username)})
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route("/fetch", methods=["POST"])
def fetch_route():
    """Fetch remote resource with SSRF protection"""
    try:
        if not request.json or "url" not in request.json:
            return jsonify({"error": "URL is required"}), 400
        
        url = request.json["url"]
        data = fetch_remote_resource(url)
        return jsonify({"data": data})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route("/backup", methods=["POST"])
def backup_route():
    """Run backup with command injection protection"""
    try:
        if not request.json or "filename" not in request.json:
            return jsonify({"error": "Filename is required"}), 400
        
        filename = request.json["filename"]
        run_backup(filename)
        return jsonify({"status": "ok"})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route("/config", methods=["POST"])
def config_route():
    """Load configuration without arbitrary code execution"""
    try:
        if not request.data:
            return jsonify({"error": "Configuration data is required"}), 400
        
        cfg = load_config(request.data.decode())
        return jsonify(cfg)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    # Disable debug mode in production
    app.run(debug=False, host='127.0.0.1', port=5000)