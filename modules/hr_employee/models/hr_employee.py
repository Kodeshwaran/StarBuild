from core.base.models import Model, fields

class Employee(Model):
    full_name = fields.Char("Full Name")
    dob = fields.Date("Date of Birth")
    gender = fields.Selection("Gender", choices=["Male", "Female", "Other"])
    nationality = fields.Char("Nationality")
    mobile_phone = fields.Char("Mobile Phone")
    email = fields.Char("Email")
    employee_id = fields.Char("Employee ID")
    is_active = fields.Boolean("Active")
