# db.py
import pymysql
from pymysql.cursors import DictCursor

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASS = ""        # set your XAMPP MySQL password if any
DB_NAME = "newsdb"

def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        port=DB_PORT,
        cursorclass=DictCursor,
        autocommit=False,
        connect_timeout=5
    )
