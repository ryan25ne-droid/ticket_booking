from database import get_connection

conn = get_connection()
with conn.cursor() as cur:
    cur.execute("SELECT * FROM events")
    print(cur.fetchall())
conn.close()