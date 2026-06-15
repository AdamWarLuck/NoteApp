import argparse
import shlex
import sys
import logging
import os
import json
from database import init_db
import auth
import notes
import watchdog
import update

# Настройка логирования
logging.basicConfig(filename='app.log', level=logging.ERROR,
                    format='[%(asctime)s] [ERROR] [%(message)s]')


def handle_exception(e):
    print(f"[ОШИБКА] {e}")
    logging.error(str(e))


def setup_parser():
    parser = argparse.ArgumentParser(description="NoteApp Interactive Console", add_help=False)
    subparsers = parser.add_subparsers(dest="command")

    # Auth
    p_login = subparsers.add_parser("login")
    p_login.add_argument("--user", required=True)
    p_login.add_argument("--password", required=True)
    subparsers.add_parser("logout")

    # Notes
    p_note = subparsers.add_parser("note")
    note_sub = p_note.add_subparsers(dest="action")

    p_create = note_sub.add_parser("create")
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--body", required=True)

    note_sub.add_parser("list")

    p_get = note_sub.add_parser("get")
    p_get.add_argument("--id", type=int, required=True)

    p_update = note_sub.add_parser("update")
    p_update.add_argument("--id", type=int, required=True)
    p_update.add_argument("--title", default=None)
    p_update.add_argument("--body", default=None)

    p_del = note_sub.add_parser("delete")
    p_del.add_argument("--id", type=int, required=True)

    # Watchdog
    p_wd = subparsers.add_parser("watchdog")
    wd_sub = p_wd.add_subparsers(dest="action")
    wd_sub.add_parser("start")
    wd_sub.add_parser("stop")
    wd_sub.add_parser("status")

    p_wd_config = wd_sub.add_parser("config")
    p_wd_config.add_argument("--metric", required=True, choices=['cpu', 'ram', 'hdd'])
    p_wd_config.add_argument("--enabled", required=True, choices=['true', 'false'])

    p_logs = wd_sub.add_parser("logs")
    p_logs.add_argument("--limit", type=int, default=5)

    # Admin
    p_user = subparsers.add_parser("user")
    user_sub = p_user.add_subparsers(dest="action")
    user_sub.add_parser("list")

    # Help / Update
    subparsers.add_parser("help")
    subparsers.add_parser("exit")
    subparsers.add_parser("quit")

    return parser


def execute_command(args):
    if args.command in ["exit", "quit"]:
        print("Выход из приложения...")
        sys.exit(0)
    elif args.command == "login":
        auth.login(args.user, args.password)
    elif args.command == "logout":
        auth.logout()
    elif args.command == "note":
        if args.action == "create":
            notes.create_note(args.title, args.body)
        elif args.action == "list":
            notes.list_notes()
        elif args.action == "get":
            notes.get_note(args.id)
        elif args.action == "update":
            notes.update_note(args.id, args.title, args.body)
        elif args.action == "delete":
            notes.delete_note(args.id)
        else:
            print("Используйте: note [create|list|get|update|delete] --help")
    elif args.command == "watchdog":
        if args.action in ["start", "stop", "status"]:
            watchdog.check_metrics()
        elif args.action == "config":
            watchdog.config_watchdog(args.metric, args.enabled)
        elif args.action == "logs":
            watchdog.show_logs(args.limit)
        else:
            print("Используйте: watchdog [start|stop|status|config|logs] --help")
    elif args.command == "user":
        if args.action == "list":
            auth.require_role('admin')
            print("Список пользователей (доступно только admin). Функция в разработке.")
        else:
            print("Используйте: user list")
    elif args.command == "help":
        update.check_update()
        print("\n=== Доступные команды ===")
        print("  login --user <login> --password <pass>")
        print("  logout")
        print("  note create --title <title> --body <body>")
        print("  note list")
        print("  note get --id <id>")
        print("  note update --id <id> [--title <title>] [--body <body>]")
        print("  note delete --id <id>")
        print("  watchdog [start|stop|status|logs --limit <n>]")
        print("  watchdog config --metric <cpu|ram|hdd> --enabled <true|false>")
        print("  user list (только admin)")
        print("  exit / quit (выход)")
        print("=========================\n")
    else:
        print("Неизвестная команда. Введите 'help' для справки.")


def main():
    init_db()

    # Создаем dummy файлы для теста обновлений
    if not os.path.exists("version.json"):
        with open("version.json", "w") as f:
            json.dump({"Version": "1.0.0"}, f)

    parser = setup_parser()

    print("=" * 60)
    print("  NoteApp Console v1.0 (Интерактивный режим)")
    print("  Введите 'help' для списка команд или 'exit' для выхода.")
    print("=" * 60)

    while True:
        try:
            # Запрашиваем ввод у пользователя
            user_input = input("\nNoteApp> ").strip()

            if not user_input:
                continue

            # shlex.split корректно разбивает строку, сохраняя текст в кавычках как один аргумент
            # Например: note create --title "Моя заметка" --body "Текст"
            args_list = shlex.split(user_input)

            # Парсим аргументы. Если ошибка, argparse выбросит SystemExit, который мы перехватим
            args = parser.parse_args(args_list)

            # Выполняем команду
            execute_command(args)

        except SystemExit:
            # argparse вызывает sys.exit() при ошибках парсинга или --help.
            # Мы перехватываем это, чтобы не закрывать консоль.
            pass
        except KeyboardInterrupt:
            print("\nВыход из приложения...")
            break
        except Exception as e:
            handle_exception(e)


if __name__ == "__main__":
    main()