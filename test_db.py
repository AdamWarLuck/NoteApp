import unittest
import sqlite3
import os
import database  # Импортируем сам модуль, чтобы переопределить имя БД
from database import init_db, get_db

# Используем отдельную базу только для тестов
TEST_DB_NAME = "test_noteapp.db"


class TestDatabaseModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 1. Переключаем модуль database на тестовую БД
        database.DB_NAME = TEST_DB_NAME

        # 2. Гарантированно удаляем старую тестовую БД, если она осталась
        if os.path.exists(TEST_DB_NAME):
            os.remove(TEST_DB_NAME)

        # 3. Инициализируем чистую БД
        init_db()

    @classmethod
    def tearDownClass(cls):
        # 4. Убираем за собой после всех тестов
        if os.path.exists(TEST_DB_NAME):
            os.remove(TEST_DB_NAME)

    def test_01_connection_works(self):
        """Проверка успешного подключения к БД"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        self.assertEqual(cursor.fetchone()[0], 1)
        conn.close()  # Явное закрытие!

    def test_02_unique_login_constraint(self):
        """Проверка ограничения UNIQUE на поле login"""
        conn = get_db()
        cursor = conn.cursor()

        test_login = "test_unique_constraint_user"

        # 0. Гарантированная очистка (на случай сбоев в прошлом)
        cursor.execute("DELETE FROM users WHERE login = ?", (test_login,))
        conn.commit()

        # 1. Успешное добавление
        cursor.execute("INSERT INTO users (login, password_hash, role) VALUES (?, ?, ?)",
                       (test_login, "hash", "user"))
        conn.commit()

        # 2. Попытка добавить дубликат ДОЛЖНА вызвать IntegrityError
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("INSERT INTO users (login, password_hash, role) VALUES (?, ?, ?)",
                           (test_login, "hash2", "user"))
            conn.commit()

        conn.close()  # Явное закрытие!