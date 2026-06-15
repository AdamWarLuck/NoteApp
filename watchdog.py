import psutil
from database import get_db
from auth import require_role


def check_metrics():
    require_role('admin')  # Запуск/остановка только для admin
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    hdd = psutil.disk_usage('/').percent

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO watchdog_logs (cpu, ram, hdd) VALUES (?, ?, ?)", (cpu, ram, hdd))
    conn.commit()
    conn.close()
    print(f"WatchDog: Метрики собраны. CPU: {cpu}%, RAM: {ram}%, HDD: {hdd}%")


def config_watchdog(metric, enabled):
    # Менеджер и Админ могут менять конфигурацию
    require_role('manager')
    if metric not in ['cpu', 'ram', 'hdd']:
        raise Exception("[ОШИБКА] Неверная метрика. Доступны: cpu, ram, hdd")

    # В MVP мы просто логируем действие, в полной версии тут был бы UPDATE таблицы конфигураций
    print(f"Конфигурация WatchDog обновлена: метрика '{metric}' установлена в {enabled}")


def show_logs(limit=5):
    # Просмотр логов безопасности - только для Admin
    require_role('admin')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM watchdog_logs ORDER BY id DESC LIMIT ?", (limit,))
    logs = cursor.fetchall()
    conn.close()
    if not logs:
        print("Логи пусты.")
    else:
        for log in logs:
            print(f"[{log['timestamp']}] CPU: {log['cpu']}% | RAM: {log['ram']}% | HDD: {log['hdd']}%")