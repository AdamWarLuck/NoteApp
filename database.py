import sqlite3
import bcrypt
import os

DB_NAME = "noteapp.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    # Таблица пользователей
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        login TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        is_active INTEGER DEFAULT 1
    )''')
    # Таблица заметок
    cursor.execute('''CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        body TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    # Таблица логов WatchDog
    cursor.execute('''CREATE TABLE IF NOT EXISTS watchdog_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cpu REAL,
        ram REAL,
        hdd REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Создаем админа по умолчанию, если его нет
    cursor.execute("SELECT id FROM users WHERE login = 'admin'")
    if not cursor.fetchone():
        hashed = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
        cursor.execute("INSERT INTO users (login, password_hash, role) VALUES (?, ?, ?)",
                       ("admin", hashed.decode('utf-8'), "admin"))
    conn.commit()
    conn.close()