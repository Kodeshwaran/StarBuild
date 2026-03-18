import os
import xml.etree.ElementTree as ET
import re

BASE_TEMPLATE = "core/base/templates/base.html"

def render_element(element, field_meta):
    if not hasattr(element, "tag"):
        return ""

    tag = element.tag.lower()
    
    # Handle field/input
    if tag == "field" or tag == "input":
        name = element.attrib.get("name")
        field_obj = field_meta.get(name)
        if not field_obj:
            return ""
        label = getattr(field_obj, "label", name.replace("_", " ").title())
        html = "<div class='form-group'>"
        html += f"<label for='{name}'>{label}</label>"

        if field_obj.field_type == "text":
            html += f"<input type='text' id='{name}' name='{name}' class='form-control'/>"
        elif field_obj.field_type == "date":
            html += f"<input type='date' id='{name}' name='{name}' class='form-control'/>"
        elif field_obj.field_type == "number":
            html += f"<input type='number' id='{name}' name='{name}' class='form-control'/>"
        elif field_obj.field_type == "checkbox":
            html += f"<input type='checkbox' id='{name}' name='{name}' class='form-check-input'/>"
        elif field_obj.field_type == "select":
            options = "".join([f"<option value='{c}'>{c}</option>" for c in field_obj.kwargs.get("choices", [])])
            html += f"<select id='{name}' name='{name}' class='form-control'>{options}</select>"

        html += "</div>"
        return html

    elif tag == "separator":
        return "<hr class='separator'/>"

    elif tag == "main":
        children_html = "".join(render_element(child, field_meta) for child in element)
        return f"<div class='main'>{children_html}</div>"

    elif tag in ["main", "group"]:
        # Wrap children inside a div with class 'cluster' for styling
        children_html = "".join(render_element(child, field_meta) for child in element)
        return f"<div class='main'>{children_html}</div>"

    elif tag in ["section", "sheet"]:
        # Wrap children inside a div with class 'section' for styling
        children_html = "".join(render_element(child, field_meta) for child in element)
        return f"<div class='section'>{children_html}</div>"

    else:
        # Default: render children recursively
        return "".join(render_element(child, field_meta) for child in element)

def render_page(file_path, model_cls=None, context=None):
    if context is None:
        context = {}

    context.setdefault("body_class", "with-navbar")
    page_content = ""
    xml_css = ""

    is_xml = file_path.endswith(".xml")

    if is_xml:
        if model_cls is None:
            raise ValueError("model_cls is required to render XML forms")

        # Read the XML file
        with open(file_path, encoding="utf-8") as f:
            raw_xml = f.read().strip()

        # If file is empty or fully commented, show empty page
        if not raw_xml or raw_xml.startswith("<!--") or raw_xml == "":
            page_content = "<div class='form-container'><div class='empty-page'></div></div>"
        else:
            tree = ET.ElementTree(ET.fromstring(raw_xml))
            root = tree.getroot()
            fields_meta = model_cls._meta()

           

            title = root.attrib.get("string", "")
            page_content = f"<div class='form-container'><h2>{title}</h2><form method='post'>"

            # Render only real children
            for child in root:
                page_content += render_element(child, fields_meta)

            page_content += "</form></div>"

    else:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Template not found: {file_path}")
        with open(file_path, encoding="utf-8") as f:
            page_content = f.read()

    # Load base template
    if not os.path.exists(BASE_TEMPLATE):
        raise FileNotFoundError(f"Base template not found: {BASE_TEMPLATE}")
    with open(BASE_TEMPLATE, encoding="utf-8") as f:
        base_content = f.read()

    # Inject title
    base_content = re.sub(
        r'{% block title %}.*?{% endblock %}',
        context.get("page_title", "Page"),
        base_content,
        flags=re.DOTALL
    )

    if is_xml:
        base_content = re.sub(
            r'{% block css %}.*?{% endblock %}',
            "<link rel='stylesheet' href='/base/static/css/xml_inbuilt-in.css'>",
            base_content,
            flags=re.DOTALL
        )
    else:
        base_content = re.sub(r'{% block css %}.*?{% endblock %}', '', base_content, flags=re.DOTALL)

    # Inject JS
    if is_xml:
        base_content = re.sub(r'{% block js %}.*?{% endblock %}', "<script> // Custom xml scripts here </script>", base_content, flags=re.DOTALL)
    else:
        base_content = re.sub(r'{% block js %}.*?{% endblock %}', '', base_content, flags=re.DOTALL)

    # Inject content
    base_content = re.sub(r'{% block content %}.*?{% endblock %}', page_content, base_content, flags=re.DOTALL)

    # Replace variables
    def replace_var(m):
        expr = m.group(1).strip()
        if "| safe" in expr:
            var = expr.replace("| safe", "").strip()
            return str(context.get(var, ""))
        match = re.match(r'(.+?)\s*\|\s*default\("(.+?)"\)', expr)
        if match:
            var, default_val = match.groups()
            return str(context.get(var.strip(), default_val))
        return str(context.get(expr, ""))

    base_content = re.sub(r'{{(.+?)}}', replace_var, base_content)

    return base_content
