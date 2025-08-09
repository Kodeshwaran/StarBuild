import http.server
import socketserver
import urllib.parse
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from db.database import init_db, register_employee

HOST, PORT = "localhost", 8081

init_db()  # Ensure DB exists

class RegisterHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.path = "register/register.html"
        return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        if self.path == "/register":
            length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(length).decode("utf-8")
            data = urllib.parse.parse_qs(post_data)

            name = data.get("name", [""])[0]
            email = data.get("email", [""])[0]
            password = data.get("password", [""])[0]

            if register_employee(name, email, password):
                self.send_response(302)
                self.send_header("Location", "/login/login.html")
                self.end_headers()
            else:
                self.send_response(302)
                self.send_header("Location", "/register/register.html")
                self.end_headers()

with socketserver.TCPServer((HOST, PORT), RegisterHandler) as server:
    print(f"Register Server running at http://{HOST}:{PORT}")
    server.serve_forever()
