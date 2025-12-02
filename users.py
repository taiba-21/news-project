# users.py
from db import get_connection

def get_all_users(search=""):
    q = f"%{search}%"
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, username, email, age, contact_number, role FROM users WHERE username LIKE %s OR email LIKE %s ORDER BY username", (q, q))
            return cur.fetchall()
    finally:
        conn.close()

def get_user_by_id(user_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, username, email, age, contact_number, role FROM users WHERE user_id=%s", (user_id,))
            return cur.fetchone()
    finally:
        conn.close()

def add_user(username, email, age=None, contact=None, password=None, role="author"):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO users (username, email, age, contact_number, password, role)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (username, email, age, contact, password, role))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def update_user(user_id, username, email, age, contact, password=None, role=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # update only provided fields
            cur.execute("""
                UPDATE users SET username=%s, email=%s, age=%s, contact_number=%s
                WHERE user_id=%s
            """, (username, email, age, contact, user_id))
            if password is not None:
                cur.execute("UPDATE users SET password=%s WHERE user_id=%s", (password, user_id))
            if role is not None:
                cur.execute("UPDATE users SET role=%s WHERE user_id=%s", (role, user_id))
        conn.commit()
    finally:
        conn.close()

def delete_user(user_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE user_id=%s", (user_id,))
        conn.commit()
    finally:
        conn.close()

def find_user_by_credentials(username_or_email, password):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT user_id, username, email, role FROM users
                WHERE (username=%s OR email=%s) AND password=%s
            """, (username_or_email, username_or_email, password))
            return cur.fetchone()
    finally:
        conn.close()
