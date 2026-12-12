
import sqlite3
from pathlib import Path

# Keep database file inside backend folder
DB_PATH = Path(__file__).resolve().parent / "reviews.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                label TEXT NOT NULL,
                score INTEGER NOT NULL
            )
        """)

        conn.commit()

    finally:
        conn.close()


def save_review(text, label, score):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO reviews (text, label, score)
            VALUES (?, ?, ?)
        """, (text, label, score))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def get_all_reviews():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, text, label, score
            FROM reviews
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()
