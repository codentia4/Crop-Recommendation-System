import sqlite3
import hashlib

DB_NAME = "database.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(full_name, email, mobile, location, username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users (full_name, email, mobile, location, username, password)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (full_name, email, mobile, location, username, hash_password(password)))

        conn.commit()
        conn.close()
        return True
    except:
        return False

def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM users WHERE email=? AND password=?
    """, (email, hash_password(password)))

    user = cursor.fetchone()
    conn.close()
    return user
