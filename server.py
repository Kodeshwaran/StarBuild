import http.server
import socketserver
from urllib.parse import urlparse
import os
import configuration


class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.path = "/views/templates/main.html"
        else :
             self.path = "/views/templates/handler.html"
        return super().do_GET()      

    def end_headers(self):
        self.send_header("Cache-Control","no-store ,no-cache , must-revalidate")
        self.send_header("Pragma","no-cache")
        return super().end_headers()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((configuration.HOST,configuration.PORT),MyHandler) as s:
        try:
            print(f"Server Is running at {configuration.HOST} : {configuration.PORT}")
            s.serve_forever()
        except KeyboardInterrupt:
            print("To Close the Server Ctrl + C")
        finally:
            s.server_close()