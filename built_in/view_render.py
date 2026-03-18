import xml.etree.ElementTree as ET

def render_form(model_cls, xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()

    html = f"<h2>{root.attrib.get('string', model_cls.__name__)}</h2>"
    html += "<form>"

    for elem in root:
        if elem.tag == "field":
            field_name = elem.attrib["name"]
            field_obj = model_cls._meta_fields.get(field_name)
            if not field_obj:
                continue

            label = field_obj.label or field_name.capitalize()
            html += f"<label>{label}</label><br>"
            html += f"<input type='text' name='{field_name}'><br><br>"

        else:
            # treat unknown tags (h3, br, button etc.) as HTML
            html += ET.tostring(elem, encoding="unicode")

    html += "</form>"
    return html
