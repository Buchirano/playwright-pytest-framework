"""A tiny demo application to test against.

Stdlib only, so the framework runs anywhere with no services to install.
It serves two HTML pages and a small JSON API with token auth, seeded
users, and orders. It exists to be tested; the framework is the product.

    python -m demo_app.server   # http://127.0.0.1:8765
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

USERS = [
    {"id": 1, "username": "ada", "password": "correct horse", "role": "admin"},
    {"id": 2, "username": "grace", "password": "compiler", "role": "analyst"},
    {"id": 3, "username": "alan", "password": "enigma", "role": "analyst"},
]
ORDERS = [
    {"id": 101, "user_id": 1, "item": "keyboard", "total_cents": 8900, "status": "shipped"},
    {"id": 102, "user_id": 1, "item": "monitor arm", "total_cents": 12900, "status": "processing"},
    {"id": 103, "user_id": 2, "item": "notebook", "total_cents": 1200, "status": "shipped"},
]
TOKENS: dict[str, int] = {}

LOGIN_PAGE = """<!doctype html>
<html><head><title>Demo App - Sign in</title></head>
<body>
  <h1>Sign in</h1>
  <form id="login-form">
    <label>Username <input id="username" name="username"></label>
    <label>Password <input id="password" name="password" type="password"></label>
    <button id="login-button" type="submit">Sign in</button>
  </form>
  <p id="error" role="alert" hidden>Invalid username or password</p>
  <script>
    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const body = JSON.stringify({
        username: document.getElementById('username').value,
        password: document.getElementById('password').value});
      const res = await fetch('/api/login', {method: 'POST', headers: {'Content-Type': 'application/json'}, body});
      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('token', data.token);
        window.location = '/dashboard';
      } else {
        document.getElementById('error').hidden = false;
      }
    });
  </script>
</body></html>"""

DASHBOARD_PAGE = """<!doctype html>
<html><head><title>Demo App - Dashboard</title></head>
<body>
  <h1 id="welcome">Dashboard</h1>
  <p id="order-count"></p>
  <ul id="orders"></ul>
  <script>
    (async () => {
      const token = localStorage.getItem('token');
      const res = await fetch('/api/orders', {headers: {'Authorization': 'Bearer ' + token}});
      if (!res.ok) { window.location = '/'; return; }
      const orders = await res.json();
      document.getElementById('order-count').textContent = orders.length + ' orders';
      const list = document.getElementById('orders');
      for (const o of orders) {
        const li = document.createElement('li');
        li.className = 'order';
        li.textContent = o.item + ' - ' + o.status;
        list.appendChild(li);
      }
    })();
  </script>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep test output clean
        pass

    def _send(self, code, body, content_type="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _auth_user(self):
        header = self.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            uid = TOKENS.get(header[7:])
            if uid is not None:
                return next(u for u in USERS if u["id"] == uid)
        return None

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self._send(200, LOGIN_PAGE, "text/html")
        if path == "/dashboard":
            return self._send(200, DASHBOARD_PAGE, "text/html")
        if path == "/api/users":
            if not self._auth_user():
                return self._send(401, {"error": "unauthorized"})
            return self._send(200, [{k: u[k] for k in ("id", "username", "role")} for u in USERS])
        if path.startswith("/api/users/"):
            if not self._auth_user():
                return self._send(401, {"error": "unauthorized"})
            try:
                uid = int(path.rsplit("/", 1)[1])
            except ValueError:
                return self._send(404, {"error": "not found"})
            user = next((u for u in USERS if u["id"] == uid), None)
            if user is None:
                return self._send(404, {"error": "not found"})
            return self._send(200, {k: user[k] for k in ("id", "username", "role")})
        if path == "/api/orders":
            user = self._auth_user()
            if not user:
                return self._send(401, {"error": "unauthorized"})
            mine = ORDERS if user["role"] == "admin" else [o for o in ORDERS if o["user_id"] == user["id"]]
            return self._send(200, mine)
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/login":
            length = int(self.headers.get("Content-Length", 0))
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                return self._send(400, {"error": "bad json"})
            user = next((u for u in USERS
                         if u["username"] == payload.get("username")
                         and u["password"] == payload.get("password")), None)
            if user is None:
                return self._send(401, {"error": "invalid credentials"})
            token = f"tok-{user['id']}-demo"
            TOKENS[token] = user["id"]
            return self._send(200, {"token": token, "user_id": user["id"]})
        return self._send(404, {"error": "not found"})


def main(port: int = 8765) -> None:
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
