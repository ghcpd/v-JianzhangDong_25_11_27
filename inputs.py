import json
import sqlite3
import requests
import os
import re
import subprocess
from flask import Flask, request, jsonify
from urllib.parse import urlparse

app = Flask(__name__)

# Load sensitive data from environment variables
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY", "")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
JWT_SECRET = os.environ.get("JWT_SECRET", "")

# Whitelist for allowed domains in SSRF protection
ALLOWED_DOMAINS = os.environ.get("ALLOWED_DOMAINS", "example.com,api.example.com").split(",")


def get_user_by_name(username):
    """Fetch user by name using parameterized query to prevent SQL injection"""
    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    # Use parameterized query to prevent SQL injection
    query = "SELECT id, name, email FROM users WHERE name = ?"
    print("Executing:", query, "with parameter:", username)

    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    """Fetch remote resource with SSRF protection"""
    # Parse and validate URL
    try:
        parsed = urlparse(url)
        
        # Check if scheme is allowed
        if parsed.scheme not in ['http', 'https']:
            raise ValueError("Only HTTP and HTTPS schemes are allowed")
        
        # Check if domain is in whitelist
        if parsed.netloc not in ALLOWED_DOMAINS:
            raise ValueError(f"Domain {parsed.netloc} is not in allowed domains")
        
        # Set timeout to prevent hanging
        res = requests.get(url, timeout=5)
        return res.text
    except Exception as e:
        return f"Error: {str(e)}"


def run_backup(filename):
    """Run backup with input validation to prevent command injection"""
    # Validate filename to prevent command injection
    # Only allow alphanumeric, dots, underscores, and hyphens
    if not re.match(r'^[\w\-\.]+$', filename):
        raise ValueError("Invalid filename: only alphanumeric characters, dots, underscores, and hyphens are allowed")
    
    # Use subprocess with list arguments instead of shell=True
    try:
        subprocess.run(
            ['tar', '-czf', 'backup.tar.gz', filename],
            check=True,
            timeout=30,
            capture_output=True
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Backup failed: {e.stderr.decode()}")
    except FileNotFoundError:
        # Fallback for Windows or systems without tar
        raise RuntimeError("tar command not found. Backup operation not supported on this system.")


def load_config(config_str):
    """Load configuration from JSON string only - no eval()"""
    try:
        return json.loads(config_str)
    except json.JSONDecodeError as e:
        # Never use eval() - it's a critical security vulnerability
        raise ValueError(f"Invalid JSON configuration: {str(e)}")


@app.route("/user", methods=["GET"])
def user_route():
    """User lookup endpoint with input validation"""
    username = request.args.get("username", "")
    
    # Validate username
    if not username or len(username) > 100:
        return jsonify({"error": "Invalid username"}), 400
    
    try:
        data = get_user_by_name(username)
        return jsonify({"data": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/fetch", methods=["POST"])
def fetch_route():
    """Fetch endpoint with SSRF protection"""
    if not request.json or "url" not in request.json:
        return jsonify({"error": "Missing URL parameter"}), 400
    
    url = request.json["url"]
    try:
        data = fetch_remote_resource(url)
        return jsonify({"data": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/backup", methods=["POST"])
def backup_route():
    """Backup endpoint with command injection protection"""
    if not request.json or "filename" not in request.json:
        return jsonify({"error": "Missing filename parameter"}), 400
    
    filename = request.json["filename"]
    try:
        run_backup(filename)
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/config", methods=["POST"])
def config_route():
    """Config endpoint - only accepts JSON"""
    try:
        cfg = load_config(request.data.decode())
        return jsonify(cfg)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    # Never run with debug=True in production
    app.run(debug=False, host='127.0.0.1')