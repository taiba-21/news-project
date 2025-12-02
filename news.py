# news.py
from db import get_connection

def get_news_by_user(user_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT n.news_id, n.title, n.body, n.created_at, n.user_id, u.username
                FROM news n JOIN users u ON n.user_id=u.user_id
                WHERE n.user_id=%s
                ORDER BY n.created_at DESC
            """, (user_id,))
            return cur.fetchall()
    finally:
        conn.close()

def get_all_news(search=""):
    q = f"%{search}%"
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT n.news_id, n.title, n.body, n.created_at, n.user_id, u.username
                FROM news n JOIN users u ON n.user_id=u.user_id
                WHERE n.title LIKE %s OR n.body LIKE %s OR u.username LIKE %s
                ORDER BY n.created_at DESC
            """, (q, q, q))
            return cur.fetchall()
    finally:
        conn.close()

def get_news(news_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT n.news_id, n.title, n.body, n.created_at, n.user_id, u.username
                FROM news n JOIN users u ON n.user_id=u.user_id
                WHERE n.news_id=%s
            """, (news_id,))
            return cur.fetchone()
    finally:
        conn.close()

def _word_count_ok(text, min_words=20):
    # count words (simple split)
    words = [w for w in text.strip().split() if w]
    return len(words) >= min_words

def add_news(title, body, user_id):
    if not _word_count_ok(body, 20):
        raise ValueError("News body must be at least 20 words.")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO news (title, body, user_id) VALUES (%s,%s,%s)", (title, body, user_id))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def update_news(news_id, title, body):
    if not _word_count_ok(body, 20):
        raise ValueError("News body must be at least 20 words.")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE news SET title=%s, body=%s WHERE news_id=%s", (title, body, news_id))
        conn.commit()
    finally:
        conn.close()

def delete_news(news_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM news WHERE news_id=%s", (news_id,))
        conn.commit()
    finally:
        conn.close()
