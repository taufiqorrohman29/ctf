#!/usr/bin/env python3
import json
import os
import secrets
import sqlite3
import traceback
from datetime import datetime, timezone
from html import escape
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

APP_PORT = int(os.getenv("APP_PORT", "572"))
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
DB_PATH = os.getenv("DB_PATH", "/app/data/takjil_voucher.db")
APP_SECRET = os.getenv("APP_SECRET", "replace-me-in-prod")
SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "tv_session")

# In-memory sessions are enough for this easy challenge.
SESSIONS = {}


def db_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def parse_cookies(header_value: str | None) -> SimpleCookie:
    cookie = SimpleCookie()
    if header_value:
        cookie.load(header_value)
    return cookie


def render_base(title: str, body: str, username: str | None = None) -> str:
    nav = ""
    if username:
        nav = (
            '<form method="POST" action="/logout" class="logout-form">'
            f'<span class="user-tag">Login as: {escape(username)}</span>'
            '<button type="submit">Logout</button>'
            "</form>"
        )

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width,initial-scale=1\" />
  <title>{escape(title)}</title>
  <link rel=\"stylesheet\" href=\"/static/style.css\" />
</head>
<body>
  <main class=\"container\">
    <header class=\"card header\">
      <div>
        <h1>Takjil Voucher</h1>
        <p>Internal voucher portal - Ramadhan season</p>
      </div>
      {nav}
    </header>
    {body}
    <footer>
      <small>Server time: {escape(utc_now())}</small>
    </footer>
  </main>
</body>
</html>
"""


def hash_equals(a: str, b: str) -> bool:
    if len(a) != len(b):
        return False
    result = 0
    for x, y in zip(a.encode(), b.encode()):
        result |= x ^ y
    return result == 0


def verify_password(stored_hash: str, submitted_password: str) -> bool:
    # Format: pbkdf2_sha256$iterations$salt$hex_digest
    try:
        algorithm, iter_s, salt, expected = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iter_s)
    except (ValueError, AttributeError):
        return False

    import hashlib

    computed = hashlib.pbkdf2_hmac(
        "sha256",
        submitted_password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    ).hex()
    return hash_equals(computed, expected)


class AppHandler(BaseHTTPRequestHandler):
    server_version = "TakjilVoucher/1.0"

    def log_message(self, fmt: str, *args):
        # Keep logs concise and machine-readable.
        print(f"[{utc_now()}] {self.address_string()} {fmt % args}")

    def _read_form(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        parsed = parse_qs(raw)
        return {k: v[0] for k, v in parsed.items()}

    def _send(self, status: int, body: bytes, content_type: str = "text/html; charset=utf-8", extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, location: str, extra_headers=None):
        headers = {"Location": location}
        if extra_headers:
            headers.update(extra_headers)
        self._send(HTTPStatus.FOUND, b"", extra_headers=headers)

    def _json(self, status: int, payload: dict):
        encoded = json.dumps(payload).encode("utf-8")
        self._send(status, encoded, content_type="application/json; charset=utf-8")

    def _session_id(self) -> str | None:
        cookies = parse_cookies(self.headers.get("Cookie"))
        morsel = cookies.get(SESSION_COOKIE_NAME)
        return morsel.value if morsel else None

    def _current_user(self):
        sid = self._session_id()
        if not sid:
            return None
        user_id = SESSIONS.get(sid)
        if not user_id:
            return None

        with db_conn() as conn:
            user = conn.execute(
                "SELECT id, username, role FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
        return user

    def _require_login(self):
        user = self._current_user()
        if user is None:
            self._redirect("/login")
            return None
        return user

    def do_GET(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/":
                user = self._current_user()
                self._redirect("/dashboard" if user else "/login")
                return

            if path == "/login":
                self.render_login()
                return

            if path == "/dashboard":
                self.render_dashboard()
                return

            if path.startswith("/voucher/"):
                self.render_voucher_page(path)
                return

            if path.startswith("/api/voucher/"):
                self.api_voucher_detail(path)
                return

            if path == "/static/style.css":
                self.serve_css()
                return

            self.not_found()
        except Exception:
            traceback.print_exc()
            self.internal_error()

    def do_POST(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/login":
                self.handle_login()
                return

            if path == "/logout":
                self.handle_logout()
                return

            self.not_found()
        except Exception:
            traceback.print_exc()
            self.internal_error()

    def render_login(self, error: str | None = None):
        user = self._current_user()
        if user:
            self._redirect("/dashboard")
            return

        err_html = f"<p class='error'>{escape(error)}</p>" if error else ""
        body = f"""
<section class=\"card\">
  <h2>Login</h2>
  <p>Gunakan akun peserta yang diberikan panitia.</p>
  {err_html}
  <form method=\"POST\" action=\"/login\" class=\"stack\">
    <label>Username
      <input type=\"text\" name=\"username\" required autocomplete=\"off\" />
    </label>
    <label>Password
      <input type=\"password\" name=\"password\" required />
    </label>
    <button type=\"submit\">Login</button>
  </form>
</section>
"""
        html = render_base("Login - Takjil Voucher", body)
        self._send(HTTPStatus.OK, html.encode("utf-8"))

    def handle_login(self):
        form = self._read_form()
        username = form.get("username", "")
        password = form.get("password", "")

        with db_conn() as conn:
            user = conn.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()

        if not user or not verify_password(user["password_hash"], password):
            self.render_login(error="Username atau password salah")
            return

        sid = secrets.token_hex(24)
        SESSIONS[sid] = user["id"]

        self._redirect(
            "/dashboard",
            extra_headers={
                "Set-Cookie": (
                    f"{SESSION_COOKIE_NAME}={sid}; HttpOnly; Path=/; SameSite=Lax"
                )
            },
        )

    def handle_logout(self):
        sid = self._session_id()
        if sid and sid in SESSIONS:
            del SESSIONS[sid]

        self._redirect(
            "/login",
            extra_headers={
                "Set-Cookie": f"{SESSION_COOKIE_NAME}=; HttpOnly; Path=/; Max-Age=0; SameSite=Lax"
            },
        )

    def render_dashboard(self):
        user = self._require_login()
        if user is None:
            return

        with db_conn() as conn:
            vouchers = conn.execute(
                """
                SELECT id, title, code, created_at
                FROM vouchers
                WHERE owner_id = ?
                ORDER BY id ASC
                """,
                (user["id"],),
            ).fetchall()

        rows = ""
        for v in vouchers:
            rows += (
                "<tr>"
                f"<td>{v['id']}</td>"
                f"<td>{escape(v['title'])}</td>"
                f"<td>{escape(v['code'])}</td>"
                f"<td>{escape(v['created_at'])}</td>"
                f"<td><a href='/voucher/{v['id']}'>Open</a></td>"
                "</tr>"
            )

        if not rows:
            rows = "<tr><td colspan='5'>Belum ada voucher</td></tr>"

        body = f"""
<section class=\"card\">
  <h2>Dashboard</h2>
  <p>Daftar voucher akun kamu:</p>
  <table>
    <thead>
      <tr><th>ID</th><th>Title</th><th>Code</th><th>Created</th><th>Detail</th></tr>
    </thead>
    <tbody>{rows}</tbody>
  </table>
</section>
"""
        html = render_base("Dashboard - Takjil Voucher", body, username=user["username"])
        self._send(HTTPStatus.OK, html.encode("utf-8"))

    def render_voucher_page(self, path: str):
        user = self._require_login()
        if user is None:
            return

        voucher_id = path.split("/voucher/", 1)[-1]
        if not voucher_id.isdigit():
            self.not_found()
            return

        body = f"""
<section class=\"card\">
  <h2>Voucher Detail</h2>
  <p>ID Voucher: <code>{escape(voucher_id)}</code></p>
  <pre id=\"voucher-json\">Loading...</pre>
</section>
<script>
(async () => {{
  try {{
    const res = await fetch('/api/voucher/{escape(voucher_id)}');
    const data = await res.json();
    document.getElementById('voucher-json').textContent = JSON.stringify(data, null, 2);
  }} catch (e) {{
    document.getElementById('voucher-json').textContent = 'Error loading voucher';
  }}
}})();
</script>
"""
        html = render_base("Voucher Detail - Takjil Voucher", body, username=user["username"])
        self._send(HTTPStatus.OK, html.encode("utf-8"))

    def api_voucher_detail(self, path: str):
        user = self._current_user()
        if user is None:
            self._json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
            return

        voucher_id = path.split("/api/voucher/", 1)[-1]
        if not voucher_id.isdigit():
            self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid voucher id"})
            return

        with db_conn() as conn:
            voucher = conn.execute(
                """
                SELECT id, owner_id, title, code, note, created_at
                FROM vouchers
                WHERE id = ?
                """,
                (int(voucher_id),),
            ).fetchone()

        if voucher is None:
            self._json(HTTPStatus.NOT_FOUND, {"error": "voucher not found"})
            return

        # Intentional vulnerability for CTF: no ownership check here (IDOR).
        self._json(
            HTTPStatus.OK,
            {
                "id": voucher["id"],
                "owner_id": voucher["owner_id"],
                "title": voucher["title"],
                "code": voucher["code"],
                "note": voucher["note"],
                "created_at": voucher["created_at"],
            },
        )

    def serve_css(self):
        css = """
:root {
  --bg: #f8f5ef;
  --ink: #1e1e1e;
  --card: #ffffff;
  --line: #d8d0c0;
  --accent: #c85c1f;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: 'Trebuchet MS', 'Segoe UI', sans-serif;
  background: linear-gradient(135deg, #f8f5ef 0%, #f3e7ce 100%);
  color: var(--ink);
}
.container {
  max-width: 900px;
  margin: 32px auto;
  padding: 0 16px 32px;
}
.card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 18px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.06);
  margin-bottom: 16px;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}
h1, h2 {
  margin: 0 0 10px;
}
p {
  margin: 0 0 12px;
}
.stack label {
  display: block;
  margin-bottom: 10px;
}
input {
  width: 100%;
  padding: 10px;
  margin-top: 6px;
  border-radius: 8px;
  border: 1px solid var(--line);
}
button {
  padding: 10px 14px;
  border: none;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  cursor: pointer;
}
button:hover {
  opacity: 0.9;
}
.logout-form {
  display: flex;
  gap: 10px;
  align-items: center;
}
.user-tag {
  font-size: 14px;
  color: #333;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  border: 1px solid var(--line);
  padding: 10px;
  text-align: left;
}
pre {
  background: #111;
  color: #d6f5d6;
  border-radius: 8px;
  padding: 12px;
  overflow-x: auto;
}
.error {
  background: #ffe7e7;
  color: #b42323;
  border: 1px solid #f2b7b7;
  border-radius: 8px;
  padding: 10px;
}
footer {
  text-align: center;
  color: #555;
  margin-top: 8px;
}
        """.strip()
        self._send(HTTPStatus.OK, css.encode("utf-8"), content_type="text/css; charset=utf-8")

    def not_found(self):
        body = render_base(
            "Not Found",
            "<section class='card'><h2>404</h2><p>Page not found.</p></section>",
        )
        self._send(HTTPStatus.NOT_FOUND, body.encode("utf-8"))

    def internal_error(self):
        body = render_base(
            "Server Error",
            "<section class='card'><h2>500</h2><p>Internal server error.</p></section>",
        )
        self._send(HTTPStatus.INTERNAL_SERVER_ERROR, body.encode("utf-8"))


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    httpd = ThreadingHTTPServer((APP_HOST, APP_PORT), AppHandler)
    print(f"[+] Takjil Voucher listening on http://{APP_HOST}:{APP_PORT}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
