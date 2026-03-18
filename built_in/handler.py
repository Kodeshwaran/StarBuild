import http.server
import os
import importlib
import sys
import re
from urllib.parse import urlparse
from http import HTTPStatus
from built_in.render_template import render_template
ROUTES = {"GET": {}, "POST": {}}
APP_DIRS = ["core", "modules"]  # include both core and modules
from built_in.logger import logger


def load_app_routes(selected_apps=None, update=False, core_only=False):
    """
    Load or update routes from core/ and modules/ folders dynamically.
    """
    for app_dir in APP_DIRS:
        if not os.path.exists(app_dir):
            continue

        for app_name in os.listdir(app_dir):
            app_path = os.path.join(app_dir, app_name)

            if not os.path.isdir(app_path):
                continue

            # Core only mode
            if core_only and app_dir != "core":
                continue

            # Selected apps mode
            if selected_apps and app_name not in selected_apps and "all" not in selected_apps:
                continue

            routes_file = os.path.join(app_path, "routes.py")

            if os.path.exists(routes_file):
                try:
                    module_key = f"{app_dir}.{app_name}.routes"

                    if update and module_key in sys.modules:
                        del sys.modules[module_key]

                    mod = importlib.import_module(module_key)

                    if hasattr(mod, "routes"):
                        for method in ["GET", "POST"]:
                            ROUTES[method].update(mod.routes.get(method, {}))

                    logger.info(f"{'Updated' if update else 'Loaded'} routes from: {app_dir}/{app_name}")
                except Exception as e:
                    logger.warning(f"Error loading {app_dir}/{app_name}: {e}")


class MyHandler(http.server.SimpleHTTPRequestHandler):

    def do_GET(self):
        self.handle_request("GET")

    def do_POST(self):
        self.handle_request("POST")

    def handle_request(self, method):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        clean_path = path.lstrip("/")

        # Static files
        if "/static/" in clean_path:
            parts = clean_path.split("/", 2)

            if len(parts) >= 3:
                app_name = parts[0]
                sub_path = os.path.join(parts[1], parts[2])

                project_root = os.path.abspath(os.getcwd())

                # core path
                core_static = os.path.join(project_root, "core", app_name, sub_path)
                if os.path.isfile(core_static):
                    return self.serve_file(core_static)

                # modules path
                module_static = os.path.join(project_root, "modules", app_name, sub_path)
                if os.path.isfile(module_static):
                    return self.serve_file(module_static)

            self.send_error(404, f"Static File Not Found: {clean_path}")
            return

        # Module routes
        if path in ROUTES[method]:
            ROUTES[method][path](self)
            return

        # Root fallback
        if path == "/":
            index_path = os.path.join("../core", "auth", "templates", "main.html")
            return self.serve_file(index_path)

        # 404 fallback
        self.send_error(HTTPStatus.NOT_FOUND, "Page Not Found")

    def serve_file(self, filepath):
        try:
            with open(filepath, "rb") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(filepath))
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        except OSError:
            self.send_error(404, "File not found")

    def serve_static_file(self, path):
        path = path.split("?", 1)[0]

        parts = path.lstrip("/").split("/")

        if len(parts) < 3 or parts[1] != "static":
            self.send_error(404, "Invalid Static Path")
            return

        module_name = parts[0]
        static_subpath = parts[1:]

        # Check inside core
        core_path = os.path.join("../core", module_name, *static_subpath)
        if os.path.exists(core_path) and os.path.isfile(core_path):
            return self._send_file(core_path)

        # Check inside modules
        module_path = os.path.join("../modules", module_name, *static_subpath)
        if os.path.exists(module_path) and os.path.isfile(module_path):
            return self._send_file(module_path)
        logger.warning(f"Static file not found: {path}")
        self.send_error(404, f"Static File Not Found: {path}")

    def _send_file(self, file_path):
        try:
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(file_path))
            self.send_header("Content-Length", str(os.path.getsize(file_path)))
            self.end_headers()

            with open(file_path, "rb") as f:
                self.wfile.write(f.read())

        except Exception as e:
            logger.warning(f"Error sending file {file_path}: {e}")
            self.send_error(500, "Error serving file")

    def serve_template(self, module_name, template_name, context=None):
        try:
            html = render_template(template_name, context)

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(html.encode())))
            self.end_headers()

            self.wfile.write(html.encode())

        except Exception as e:
            logger.warning(f"Error rendering template {template_name}: {e}")
            self.send_error(500, "Error rendering template.")