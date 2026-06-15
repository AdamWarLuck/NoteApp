import unittest
import os
import json
from unittest.mock import patch
import update


class TestUpdateModule(unittest.TestCase):
    @patch('builtins.input', return_value='y')
    def test_01_update_logic(self, mock_input):
        """Система корректно определяет обновление и обновляет файл версии"""
        local_file = "version.json"
        remote_file = "version_remote.json"

        # Создаем тестовые файлы
        with open(local_file, "w") as f:
            json.dump({"Version": "1.0.0"}, f)
        with open(remote_file, "w") as f:
            json.dump({"Version": "1.1.0"}, f)

        # Запускаем проверку (input замокан как 'y')
        update.check_update()

        # Проверяем результат
        with open(local_file, "r") as f:
            updated_data = json.load(f)

        self.assertEqual(updated_data["Version"], "1.1.0")

        # Очистка
        if os.path.exists(remote_file):
            os.remove(remote_file)