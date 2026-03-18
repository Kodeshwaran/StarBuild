import psycopg2

try:
    db_conn = psycopg2.connect(
        dbname="erp_db",
        user="postgres",
        password="6945",
        host="localhost",
        port=5432
    )

    db_conn.autocommit = True

except Exception as e:
    print("DB connection failed:", e)
    raise e