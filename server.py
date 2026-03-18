import os
import socketserver
import path_configuration.configuration as configuration
from built_in.handler import MyHandler, load_app_routes
from db_connect.db import db_conn 
from modules.hr_employee.models.hr_employee import Employee
from built_in.logger import logger

# Employee.create_table()  # creates the "employee" table if it doesn't exist

# --- Load all routes at startup (core + modules) ---
load_app_routes(core_only=False)  # load everything automatically

socketserver.TCPServer.allow_reuse_address = True

if __name__ == "__main__":
    with socketserver.TCPServer((configuration.HOST, configuration.PORT), MyHandler) as server:
        try:
            logger.info(f"server a running at {configuration.HOST}:{configuration.PORT}")
            server.serve_forever()
        except KeyboardInterrupt:
            logger.warning(f" Server stopped by user")
        finally:
            server.server_close()
            if db_conn:           
                db_conn.close()
                logger.warning(f"DB connection closed")

