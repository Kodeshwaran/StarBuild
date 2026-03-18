import re
import os

BASE_TEMPLATE = "core/base/templates/base.html"

def render_template(template_path, context=None):
    if context is None:
        context = {}

    context.setdefault("body_class", "with-navbar")

    # Load child template content
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template not found: {template_path}")
    
    with open(template_path, "r", encoding="utf-8") as f:
        child_content = f.read().strip()

    # Load base template (always wrap)
    if not os.path.exists(BASE_TEMPLATE):
        raise FileNotFoundError(f"Base template not found: {BASE_TEMPLATE}")
    
    with open(BASE_TEMPLATE, "r", encoding="utf-8") as f:
        base_content = f.read() 
    blocks_in_base = re.findall(r'{% block (.+?) %}(.*?){% endblock %}', base_content, flags=re.DOTALL)

    for block_name, default_content in blocks_in_base:
        # Look for matching block in child template
        match = re.search(
            r'{% block ' + re.escape(block_name) + r' %}(.*?){% endblock %}', 
            child_content, flags=re.DOTALL
        )
        if match:
            replacement = match.group(1).strip()
        else:
            # No block in child → keep base default or inject whole content for 'content' block
            if block_name == "content":
                replacement = child_content
            else:
                replacement = default_content

        # Replace the block in base
        base_content = re.sub(
            r'{% block ' + re.escape(block_name) + r' %}.*?{% endblock %}',
            replacement,
            base_content,
            flags=re.DOTALL
        )

    # --- Replace variables ---
    def replace_var(m):
        expr = m.group(1).strip()

        # safe filter → output raw HTML
        if "| safe" in expr:
            var = expr.replace("| safe", "").strip()
            return str(context.get(var, ""))

        # default filter
        if "| default(" in expr:
            var, default_val = re.match(r'(.+?)\s*\|\s*default\("(.+?)"\)', expr).groups()
            return str(context.get(var.strip(), default_val))

        return str(context.get(expr, ""))


    base_content = re.sub(r'{{(.+?)}}', replace_var, base_content)

    return base_content
