import unittest
import os
import json
import database
from database import init_db
import auth

TEST_DB_NAME = "test_noteapp.db"


class TestAuthModule(unittest.TestCase):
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
        # Гарантированная очистка сессии перед каждым тестом
        self._cleanup_session()

    def tearDown(self):
        # Гарантированная очистка после каждого теста
        self._cleanup_session()

    def _cleanup_session(self):
        """Вспомогательный метод для надежного удаления файла сессии"""
        if os.path.exists(auth.SESSION_FILE):
            try:
                os.remove(auth.SESSION_FILE)
            except PermissionError:
                # Если файл заблокирован, пробуем очистить его содержимое
                with open(auth.SESSION_FILE, "w") as f:
                    f.write("")

    def test_01_login_success(self):
        """Успешный вход создает файл сессии с правильной ролью"""
        auth.login("admin", "admin123")
        self.assertTrue(os.path.exists(auth.SESSION_FILE), "Файл сессии должен быть создан")

        with open(auth.SESSION_FILE, "r") as f:
            session = json.load(f)
        self.assertEqual(session["role"], "admin")

        # Явно завершаем сессию, чтобы не полагаться только на tearDown
        auth.logout()

    def test_02_login_fail(self):
        """Неверный пароль вызывает исключение и не создает сессию"""
        # Двойная гарантия: очищаем файл прямо перед тестом
        self._cleanup_session()

        with self.assertRaises(Exception) as context:
            auth.login("admin", "wrong_password")

        self.assertIn("Неверный логин или пароль", str(context.exception))

        # Проверяем, что файл НЕ создан после неудачной попытки
        self.assertFalse(os.path.exists(auth.SESSION_FILE), "Файл сессии НЕ должен существовать при ошибке входа")