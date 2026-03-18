import os, json

def prettify_module_name(module_name: str) -> str:
    """Convert folder name like hr_employee → HR Employee"""
    return module_name.replace("_", " ").title()

def load_modules_info():
    modules_info = []
    modules_dir = "modules"
    if not os.path.exists(modules_dir):
        return modules_info

    for module_name in os.listdir(modules_dir):
        module_path = os.path.join(modules_dir, module_name)
        if not os.path.isdir(module_path):
            continue

        json_file = os.path.join(module_path, "app.json")
        if os.path.exists(json_file):
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Fill defaults
                data["name"] = data.get("name", module_name.replace("_"," ").title())
                data["route"] = data.get("route", f"/{module_name}")
                data["icon"] = data.get("icon", "/base/static/img/default.png")
                data["menus"] = data.get("menus", [])
                modules_info.append(data)
    return modules_info
