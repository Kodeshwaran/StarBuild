import http.server
import socketserver
from urllib.parse import urlparse
import os

HOST = "localhost"
PORT = 5001

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if os.path.isfile("views/templadtes/main.html"):
           self.path = "views/templsates/main.html"
           return super().do_GET()      

        else :
            self.path = "views/templates/handler.html"
            return super().do_GET()      
        # else:
        #     self.path = "views/templates/handler.html"
      

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((HOST,PORT),MyHandler) as s:
        try:
            print(f"Server Is running at {HOST} : {PORT}")
            s.serve_forever()
        except KeyboardInterrupt:
            print("To Close the Server Ctrl + C")
        finally:
            s.server_close()