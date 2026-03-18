from .models import Employee
from built_in import generate_menu_html

hr_employee_menus = [
    {
        "name": "HR Employee",
        "submenu": [
            {"name": "Add Employee", "route": "/hr_employee/add"},
            {"name": "Employee List", "route": "/hr_employee/list"},
            {"name": "Attendance", "route": "/hr_employee/attendance"}
        ]
    },
    {
        "name": "Payslip",
        "submenu": [
            {"name": "Add Employee", "route": "/hr_employee/add"},
            {"name": "Employee List", "route": "/hr_employee/list"},
            {"name": "Attendance", "route": "/hr_employee/attendance"}
        ]
    }
    
]


hr_modules_menu = generate_menu_html(hr_employee_menus)

def employee_page(handler):
    context = {
        "page_title": "HR Employee",
        "username": "Admin",
        "menu": hr_modules_menu,
    }
    handler.serve_template(
        module_name="hr_employee",
        template_name="modules/hr_employee/views/employee.xml",
        context=context,
        model_cls=Employee
    )

def hr_employee_dashboard_page(handler):
    context = {
        "page_title": "HR Employee",
        "username": "Admin",
        "menu": hr_modules_menu, 
    }
    handler.serve_template(
        module_name="hr_employee",
        template_name="modules/hr_employee/templates/hr_employee_dashboard.html",
        # context=context
    )

# --- Routes ---
routes = {
    "GET": {
        "/hr_employee": hr_employee_dashboard_page,
        "/hr_employee/add": employee_page,
        "/hr_employee/list": employee_page,
        "/hr_employee/attendance": employee_page,
    },
    "POST": {}
}
