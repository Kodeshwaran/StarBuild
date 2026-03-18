import logging
import socket
from db_connect.db import db_conn

# Get DB name automatically
DB_NAME = db_conn.info.dbname

# Get system IP
hostname = socket.gethostname()
SYSTEM_IP = socket.gethostbyname(hostname)

# Colors
RESET = "\033[0m"
BLUE = "\033[34m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
MAGENTA = "\033[35m"


class ColorFormatter(logging.Formatter):

    COLORS = {
        "DEBUG": BLUE,
        "INFO": GREEN,
        "WARNING": YELLOW,
        "ERROR": RED,
        "CRITICAL": MAGENTA
    }

    def format(self, record):

        # Add custom fields
        record.system_ip = SYSTEM_IP
        record.database_name = DB_NAME

        color = self.COLORS.get(record.levelname, RESET)

        message = super().format(record)

        return f"{color}{message}{RESET}"


logger = logging.getLogger("StarBuild")
logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()

formatter = ColorFormatter(
    "%(asctime)s - %(system_ip)s - %(database_name)s - %(levelname)-8s - %(message)s"
)

handler.setFormatter(formatter)

logger.addHandler(handler)