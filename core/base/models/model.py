import sqlite3
from db_connect.db import db_conn  # global db connection
from xml.etree import ElementTree as ET

# --------------------------
# Field & Field Types
# --------------------------
class Field:
    def __init__(self, label, field_type, **kwargs):
        self.label = label
        self.field_type = field_type
        self.kwargs = kwargs

    def to_sql(self):
        mapping = {
            "text": "TEXT",
            "date": "TEXT",
            "number": "INTEGER",
            "checkbox": "BOOLEAN",
            "select": "TEXT"
        }
        return mapping[self.field_type]


class fields:
    @staticmethod
    def Char(label): return Field(label, "text")
    @staticmethod
    def Date(label): return Field(label, "date")
    @staticmethod
    def Integer(label): return Field(label, "number")
    @staticmethod
    def Boolean(label): return Field(label, "checkbox")
    @staticmethod
    def Selection(label, choices): return Field(label, "select", choices=choices)


# --------------------------
# Base Model
# --------------------------
class Model:
    def __init__(self, **kwargs):
        for field_name, field in self._meta().items():
            setattr(self, field_name, kwargs.get(field_name))
        self.id = kwargs.get("id")

    @classmethod
    def _meta(cls):
        """Return dict of model fields (excluding methods/dunders)."""
        return {
            k: v for k, v in cls.__dict__.items()
            if isinstance(v, Field)
        }

    @classmethod
    def create_table(cls):
        """Generate CREATE TABLE SQL for the model."""
        if not db_conn:
            raise Exception("Database not connected")

        table_name = cls.__name__.lower()
        fields_dict = cls._meta()

        field_defs = ["id INTEGER PRIMARY KEY AUTOINCREMENT"]
        for name, field in fields_dict.items():
            field_defs.append(f"{name} {field.to_sql()}")

        sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(field_defs)});"
        cur = db_conn.cursor()
        cur.execute(sql)
        db_conn.commit()
        cur.close()

    def save(self):
        """Insert record into PostgreSQL DB."""
        if db_conn is None:
            raise Exception("Database not connected")

        table_name = self.__class__.__name__.lower()
        fields_dict = self._meta()  # get all model fields

        col_names = ", ".join(fields_dict.keys())
        placeholders = ", ".join(["%s"] * len(fields_dict))  # PostgreSQL style
        values = [getattr(self, f) for f in fields_dict.keys()]

        sql = f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders})"
        cur = db_conn.cursor()
        cur.execute(sql, values)
        db_conn.commit()
        cur.close()


    @classmethod
    def all(cls):
        """Fetch all records from the table as list of objects."""
        if not db_conn:
            raise Exception("Database not connected")

        table_name = cls.__name__.lower()
        fields_dict = cls._meta()

        sql = f"SELECT id, {', '.join(fields_dict.keys())} FROM {table_name}"
        cur = db_conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()

        results = []
        for row in rows:
            data = dict(zip(["id"] + list(fields_dict.keys()), row))
            obj = cls(**{k: v for k, v in data.items() if k != "id"})
            obj.id = data["id"]
            results.append(obj)

        return results


# --------------------------
# XML → HTML Form Renderer
# --------------------------
def render_form_from_xml(xml_path, model_cls):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    form_html = "<form method='POST'>"

    # form title (like Odoo's <form string="Employee">)
    title = root.get("string")
    if title:
        form_html += f"<h2>{title}</h2>"

    # fields
    for field_tag in root.findall(".//field"):
        field_name = field_tag.get("name")
        field = model_cls._meta().get(field_name)

        if not field:
            continue

        if field.field_type == "text":
            form_html += f"<label>{field.label}</label><input type='text' name='{field_name}'/><br/>"
        elif field.field_type == "date":
            form_html += f"<label>{field.label}</label><input type='date' name='{field_name}'/><br/>"
        elif field.field_type == "number":
            form_html += f"<label>{field.label}</label><input type='number' name='{field_name}'/><br/>"
        elif field.field_type == "checkbox":
            form_html += f"<label>{field.label}</label><input type='checkbox' name='{field_name}'/><br/>"
        elif field.field_type == "select":
            form_html += f"<label>{field.label}</label><select name='{field_name}'>"
            for choice in field.kwargs.get("choices", []):
                form_html += f"<option value='{choice}'>{choice}</option>"
            form_html += "</select><br/>"

    form_html += "<button type='submit'>Save</button></form>"
    return form_html
