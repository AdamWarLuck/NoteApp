import bcrypt
import json
import os
from datetime import datetime, timedelta
from database import get_db

SESSION_FILE = ".session"


def login(login, password):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, login, password_hash, role, is_active FROM users WHERE login = ?", (login,))
    user = cursor.fetchone()
    conn.close()

    if not user or not user['is_active']:
        raise Exception("[ОШИБКА] Неверный логин или пароль")

    if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        session_data = {
            "user_id": user['id'],
            "login": user['login'],
            "role": user['role'],
            "expires_at": (datetime.now() + timedelta(hours=8)).isoformat()
        }
        with open(SESSION_FILE, "w") as f:
            json.dump(session_data, f)
        print(f"Добро пожаловать, {user['login']}! Роль: {user['role']}")
    else:
        raise Exception("[ОШИБКА] Неверный логин или пароль")


def logout():
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)
        print("Сессия завершена.")
    else:
        print("Сессия уже завершена.")


def get_current_session():
    if not os.path.exists(SESSION_FILE):
        raise Exception("[ОШИБКА] Требуется авторизация. Выполните: login --user <login> --password <pass>")

    with open(SESSION_FILE, "r") as f:
        session = json.load(f)

    if datetime.fromisoformat(session['expires_at']) < datetime.now():
        os.remove(SESSION_FILE)
        raise Exception("[ОШИБКА] Сессия истекла. Выполните вход заново.")
    return session


def require_role(min_required_role):
    """Проверяет, что роль пользователя >= требуемой"""
    session = get_current_session()
    # Иерархия: user (1) < manager (2) < admin (3)
    roles_hierarchy = {"user": 1, "manager": 2, "admin": 3}

    user_level = roles_hierarchy.get(session['role'], 0)
    required_level = roles_hierarchy.get(min_required_role, 0)

    if user_level < required_level:
        raise Exception(
            f"[ОШИБКА] Недостаточно прав. Требуется роль: {min_required_role} или выше. Ваша роль: {session['role']}")
    return session