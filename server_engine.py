import http.server
import socketserver
import os
from urllib.parse import urlparse
from datetime import datetime

HOST, PORT = "localhost", 8080

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path).path

        if parsed_path == "/":
            self.path = "views/templates/main.html"
        else:
            clean_path = parsed_path.lstrip("/")  # remove leading slash
            self.path = os.path.join("views", "templates", clean_path)

        if not os.path.isfile(self.path):
            self.send_error(404)
        else:
            return super().do_GET()

    def send_error(self, code, message=None, explain=None):
        if code == 404:
            self.send_response(404)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            try:
                with open("views/templates/handler.html", "rb") as f:
                    self.wfile.write(f.read())
            except FileNotFoundError:
                self.wfile.write(b"<h1>404 Not Found</h1>")
        else:
            super().send_error(code, message, explain)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Pragma", "no-cache")
        return super().end_headers()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))  # safer directory
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((HOST, PORT), MyHandler) as server:
        print(f"🌐 Server running at http://{HOST}:{PORT}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user (Ctrl + C)")
        finally:
            server.server_close()
