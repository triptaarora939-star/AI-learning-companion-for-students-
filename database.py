import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "learnmate.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS quiz_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percentage REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )""")

def add_student(name, email=""):
    with connect() as conn:
        if email:
            row = conn.execute("SELECT student_id FROM students WHERE email = ?", (email,)).fetchone()
            if row:
                conn.execute("UPDATE students SET name = ? WHERE student_id = ?", (name, row["student_id"]))
                return row["student_id"]
        cur = conn.execute(
            "INSERT INTO students(name, email, created_at) VALUES (?, ?, ?)",
            (name, email, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        return cur.lastrowid

def save_quiz_result(student_id, subject, topic, score, total, percentage):
    with connect() as conn:
        conn.execute(
            """INSERT INTO quiz_results(student_id, subject, topic, score, total, percentage, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (student_id, subject, topic, score, total, percentage, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )

def get_results(student_id):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM quiz_results WHERE student_id = ? ORDER BY result_id",
            (student_id,)
        ).fetchall()
        return [dict(row) for row in rows]
