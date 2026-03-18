def generate_menu_html(menus):
    html = ""
    for menu in menus:
        html += '<div class="dropdown">'
        html += f'<button class="dropbtn">{menu["name"]}</button>'
        html += '<div class="dropdown-content">'
        for item in menu.get("submenu", []):
            html += f'<a href="{item["route"]}">{item["name"]}</a>'
        html += "</div></div>"
    return html
