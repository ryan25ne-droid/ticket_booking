import os
import pymysql
from dbutils.pooled_db import PooledDB

pool = PooledDB(
    creator=pymysql,
    maxconnections=10,      # hard cap on simultaneous connections
    mincached=2,            # open 2 at startup, ready to use
    blocking=True,          # wait for a free connection instead of raising an error
    host=os.environ.get("DB_HOST", "localhost"),
    user=os.environ.get("DB_USER", "root"),
    password=os.environ["DB_PASSWORD"],
    database=os.environ.get("DB_NAME", "ticket_booking"),
    cursorclass=pymysql.cursors.DictCursor,
)

def get_connection():
    return pool.connection()