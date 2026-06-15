from database import get_db
from auth import get_current_session


def create_note(title, body):
    if len(title) > 255:
        raise Exception("[ОШИБКА] Заголовок не может превышать 255 символов")
    if not title or not body:
        raise Exception("[ОШИБКА] Поля title и body обязательны")

    session = get_current_session()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
                   (session['user_id'], title, body))
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    print(f"Заметка создана. ID: {note_id}")


def list_notes():
    session = get_current_session()
    conn = get_db()
    cursor = conn.cursor()
    # ИЗОЛЯЦИЯ: WHERE user_id = ?
    cursor.execute("SELECT id, title, created_at FROM notes WHERE user_id = ?", (session['user_id'],))
    notes = cursor.fetchall()
    conn.close()
    if not notes:
        print("Список заметок пуст.")
    else:
        for n in notes:
            print(f"ID: {n['id']} | {n['title']} | {n['created_at']}")


def get_note(note_id):
    session = get_current_session()
    conn = get_db()
    cursor = conn.cursor()
    # ИЗОЛЯЦИЯ: пользователь не узнает даже о существовании чужой заметки
    cursor.execute("SELECT * FROM notes WHERE id = ? AND user_id = ?", (note_id, session['user_id']))
    note = cursor.fetchone()
    conn.close()
    if not note:
        raise Exception(f"[ОШИБКА] Заметка id={note_id} не найдена")
    print(f"ID: {note['id']}\nTitle: {note['title']}\nBody: {note['body']}\nCreated: {note['created_at']}")


def update_note(note_id, title=None, body=None):
    session = get_current_session()
    if not title and not body:
        raise Exception("[ОШИБКА] Укажите хотя бы одно поле для обновления (--title или --body)")
    if title and len(title) > 255:
        raise Exception("[ОШИБКА] Заголовок не может превышать 255 символов")

    conn = get_db()
    cursor = conn.cursor()
    # Проверяем, что заметка принадлежит текущему пользователю
    cursor.execute("SELECT id FROM notes WHERE id = ? AND user_id = ?", (note_id, session['user_id']))
    if not cursor.fetchone():
        raise Exception(f"[ОШИБКА] Заметка id={note_id} не найдена")

    updates = []
    params = []
    if title:
        updates.append("title = ?")
        params.append(title)
    if body:
        updates.append("body = ?")
        params.append(body)

    params.extend([note_id, session['user_id']])
    query = f"UPDATE notes SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
    cursor.execute(query, params)
    conn.commit()
    conn.close()
    print(f"Заметка id={note_id} успешно обновлена.")


def delete_note(note_id):
    session = get_current_session()
    confirm = input(f"Удалить заметку id={note_id}? (y/n): ")
    if confirm.lower() == 'y':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, session['user_id']))
        conn.commit()
        conn.close()
        print("Заметка удалена.")
    else:
        print("Отменено.")