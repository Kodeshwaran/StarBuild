from built_in.render_template import render_template
from built_in.globals import sessions
from http.cookies import SimpleCookie




# Helper: get logged-in username from cookie
def get_logged_in_user(handler):
    cookie_header = handler.headers.get('Cookie')
    if not cookie_header:
        return None
    cookies = SimpleCookie(cookie_header)
    session_cookie = cookies.get('session_id')
    if session_cookie and session_cookie.value in sessions:
        return sessions[session_cookie.value]
    return None
                                        
# Route to render base.html
def dashboard_page(handler):
    context = {
        "username": get_logged_in_user(handler) or "Guest",
        "page_title": "StarBuild",
        "name": "Dummy"
    }
    handler.serve_template(
        module_name="base",
        template_name="core/base/templates/dashboard.html",
        context=context
    )

routes = {
    "GET": {
        "/dashboard": dashboard_page,   # You can change "/base" to "/" if you want as default
    },
    "POST": {}
}
