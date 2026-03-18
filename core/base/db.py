import sqlite3

db_conn = sqlite3.connect("app.db", check_same_thread=False)

def create_table(model_class):
    cursor = db_conn.cursor()
    table_name = model_class.__name__.lower()

    fields_sql = []
    for field_name, field in model_class.__dict__.items():
        if hasattr(field, "to_sql"):
            fields_sql.append(f"{field_name} {field.to_sql()}")

    sql = f"CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER PRIMARY KEY AUTOINCREMENT, {', '.join(fields_sql)})"
    cursor.execute(sql)
    db_conn.commit()
