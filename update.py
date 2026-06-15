import json
import os


def check_update():
    local_file = "version.json"
    remote_file = "version_remote.json"

    if not os.path.exists(remote_file):
        print("Сервер обновлений недоступен. Пропускаем проверку.")
        return

    with open(local_file, 'r') as f:
        local_v = json.load(f)['Version']
    with open(remote_file, 'r') as f:
        remote_v = json.load(f)['Version']

    if local_v == remote_v:
        print(f"Версия актуальна: v{local_v}")
        return

    print(f"Доступно обновление v{remote_v}. Установить? (y/n): ", end="")
    choice = input().strip().lower()
    if choice == 'y':
        # Упрощенная логика: просто копируем remote в local
        with open(remote_file, 'r') as src, open(local_file, 'w') as dst:
            dst.write(src.read())
        print(f"Обновлено до версии v{remote_v}")