from .models import *
import os
from built_in.globals import sessions
from http.cookies import SimpleCookie

def home_page(handler):
    template_path = "core/auth/templates/main.html"
    if not os.path.exists(template_path):
        handler.send_error(404, "Template Not Found")
        return

    handler.send_response(200)
    handler.send_header("Content-type", "text/html")
    handler.end_headers()
    with open(template_path, "rb") as f:
        handler.wfile.write(f.read())


def login_page(handler):
    template = "core/auth/templates/login.html"
    if os.path.exists(template):
        handler.send_response(200)
        handler.send_header("Content-Type", "text/html")
        handler.end_headers()
        with open(template, "rb") as f:
            handler.wfile.write(f.read())
    else:
        handler.send_error(404, "Login template not found")
       
def register_routes(routes):
    # Serve login page
    routes["GET"]["/auth/login"] = lambda handler: handler.serve_file(
        "core/auth/templates/login.html"
    )
    # Handle login form submission
    routes["POST"]["/auth/login"] = handle_login

routes = {
    "GET": {
        "/": home_page,  # Default route for /
        "/login":login_page,
        
    },
    "POST": {
        "/auth/login": handle_login  # Handle form submission

    }
}

register_routes(routes)
