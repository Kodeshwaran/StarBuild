import uuid
from urllib.parse import parse_qs
from db_connect.db import db_conn
from built_in.globals import sessions
from built_in.logger import logger

def handle_login(handler):
    """
    Handle POST request for login.
    Uses global db_conn to query the users table.
    """
    if not db_conn:
        handler.send_error(500, "Database Connection Not initialized")
        return

    # Read form data
    content_length = int(handler.headers.get('Content-Length', 0))
    post_data = handler.rfile.read(content_length).decode('utf-8')
    data = parse_qs(post_data)

    username = data.get('username', [''])[0]
    password = data.get('password', [''])[0]

    try:
        # Use global db_conn to get a cursor
        cur = db_conn.cursor()
        cur.execute("SELECT password FROM users WHERE username = %s", (username,))
        result = cur.fetchone()

        if result and result[0] == password:
            # Successful login → redirect to dashboard
            session_id = str(uuid.uuid4())
            sessions[session_id] = username
            handler.send_response(302)
            handler.send_header('Location', '/dashboard')
            handler.send_header('Set-Cookie', f'session_id={session_id}; Path=/')
            handler.end_headers()
        else:
            # Login failed → redirect back to login page with error
            handler.send_response(302)
            handler.send_header('Location', '/auth/login?error=1')
            handler.end_headers()

        cur.close()

    except Exception as e:
        logger.error("DB error:", e)
        handler.send_error(500, "Internal Server Error")
