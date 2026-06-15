import unittest
import os
import json
import database
from database import init_db, get_db
import auth
import notes

TEST_DB_NAME = "test_noteapp.db"


class TestNotesModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.DB_NAME = TEST_DB_NAME
        if os.path.exists(TEST_DB_NAME):
            os.remove(TEST_DB_NAME)
        init_db()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(TEST_DB_NAME):
            os.remove(TEST_DB_NAME)

    def setUp(self):
        if os.path.exists(auth.SESSION_FILE):
            os.remove(auth.SESSION_FILE)

        # Очищаем таблицу заметок перед каждым тестом для полной изоляции
        conn = get_db()
        conn.execute("DELETE FROM notes")
        conn.commit()
        conn.close()

    def tearDown(self):
        if os.path.exists(auth.SESSION_FILE):
            os.remove(auth.SESSION_FILE)

    def test_01_validation_and_create(self):
        """Создание заметки и валидация длины заголовка (255 символов)"""
        with open(auth.SESSION_FILE, "w") as f:
            json.dump({"user_id": 1, "login": "admin", "role": "admin", "expires_at": "2099-01-01T00:00:00"}, f)

        notes.create_note("Тест", "Текст")

        long_title = "A" * 256
        with self.assertRaises(Exception) as context:
            notes.create_note(long_title, "Текст")
        self.assertIn("255 символов", str(context.exception))

    def test_02_user_isolation(self):
        """Пользователь не может получить заметку другого пользователя"""
        # 1. Создаем заметку от имени админа (user_id = 1)
        with open(auth.SESSION_FILE, "w") as f:
            json.dump({"user_id": 1, "login": "admin", "role": "admin", "expires_at": "2099-01-01T00:00:00"}, f)
        notes.create_note("Секрет", "Данные")

        # Получаем ID созданной заметки
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM notes WHERE user_id = 1 ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()  # Явное закрытие!

        self.assertIsNotNone(row, "Заметка не была создана")
        note_id = row['id']

        # 2. Пытаемся получить её от имени другого пользователя (user_id = 99)
        with open(auth.SESSION_FILE, "w") as f:
            json.dump({"user_id": 99, "login": "hacker", "role": "user", "expires_at": "2099-01-01T00:00:00"}, f)

        with self.assertRaises(Exception) as context:
            notes.get_note(note_id)

        self.assertIn("не найдена", str(context.exception))