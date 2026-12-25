import os
import pymysql

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password=os.environ["DB_PASSWORD"],
        database="ticket_booking",
        cursorclass=pymysql.cursors.DictCursor,
    )