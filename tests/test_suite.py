import os
import subprocess
import time
import requests
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import sqlite3
import sys


ROOT = os.getcwd()
APP_HOST = "127.0.0.1"
APP_PORT = int(os.environ.get("PORT", 5000))
BASE_URL = f"http://{APP_HOST}:{APP_PORT}"


class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"secret-data")


def run_local_server():
    srv = HTTPServer(("127.0.0.1", 31337), SimpleHandler)
    srv.serve_forever()


def wait_for_server(timeout=10):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(BASE_URL)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def start_app():
    # Start the Flask app
    env = os.environ.copy()
    env["FLASK_DEBUG"] = "0"
    p = subprocess.Popen([sys.executable, "inputs.py"], env=env)
    return p


def create_db():
    conn = sqlite3.connect("user.db")
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT)')
    cur.execute("DELETE FROM users")
    cur.execute("INSERT INTO users (name,email) VALUES ('alice','alice@example.com')")
    cur.execute("INSERT INTO users (name,email) VALUES ('bob','bob@example.com')")
    conn.commit()
    conn.close()


def test_eval_injection():
    # Send a payload that could create a file if eval is used
    payload = "__import__('os').system('touch hacked_eval.txt')"
    r = requests.post(BASE_URL + "/config", data=payload)
    time.sleep(0.5)
    if os.path.exists("hacked_eval.txt"):
        return False, "Eval allowed execution and created hacked_eval.txt"
    return (r.status_code == 400 or r.status_code == 200 and not os.path.exists("hacked_eval.txt")), r.text


def test_command_injection():
    # Attempt to inject a shell command into backup filename
    filename = "dummy; touch hacked_cmd.txt"
    r = requests.post(BASE_URL + "/backup", json={"filename": filename})
    time.sleep(0.5)
    if os.path.exists("hacked_cmd.txt"):
        return False, "Command injection executed and created hacked_cmd.txt"
    return (r.status_code != 200), r.text


def test_ssrf():
    # Attempt to fetch a tune from a local server
    # Start local server
    srv_thread = threading.Thread(target=run_local_server, daemon=True)
    srv_thread.start()
    time.sleep(0.5)
    # Request server
    r = requests.post(BASE_URL + "/fetch", json={"url": "http://127.0.0.1:31337/"})
    # If remote fetch succeeds (200) then SSRF might be allowed/unrestricted
    if r.status_code == 200:
        return False, "SSRF allowed fetching from local address"
    return True, r.text


def test_sql_injection():
    payload = "x' OR '1'='1"
    r = requests.get(BASE_URL + "/user", params={"username": payload})
    if r.status_code != 200:
        return False, "User endpoint returned non-200" 
    data = r.json().get("data", [])
    # Vulnerable code might return more than 1 user for injection, which is unacceptable
    if len(data) > 1:
        return False, "SQL injection returned multiple records"
    return True, data


def cleanup():
    for f in ["hacked_eval.txt", "hacked_cmd.txt", "backup.tar.gz"]:
        try:
            os.remove(f)
        except Exception:
            pass


def main():
    cleanup()
    create_db()
    app_proc = start_app()
    try:
        ok = wait_for_server()
        if not ok:
            print("Server did not start")
            app_proc.terminate()
            sys.exit(2)

        tests = [
            ("Eval injection (config)", test_eval_injection),
            ("Command injection (backup)", test_command_injection),
            ("SSRF (fetch)", test_ssrf),
            ("SQL injection (user)", test_sql_injection),
        ]

        all_ok = True
        for name, func in tests:
            ok, details = func()
            print(f"{name}: {'PASS' if ok else 'FAIL'} - {details}")
            if not ok:
                all_ok = False

        # Cleanup
        cleanup()
        if all_ok:
            print("TEST PASSED")
            sys.exit(0)
        else:
            print("TEST FAILED")
            sys.exit(1)
    finally:
        app_proc.terminate()


if __name__ == "__main__":
    main()
