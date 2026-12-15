import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request


def get_connection(db_path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path) -> None:
    """Створює таблицю tasks, якщо її ще немає."""
    with closing(get_connection(db_path)) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL)"
        )
        conn.commit()


def get_tasks(db_path) -> list:
    with closing(get_connection(db_path)) as conn:
        rows = conn.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    return [{"id": row["id"], "title": row["title"]} for row in rows]


def export_tasks(db_path, json_path) -> int:
    """Записує всі завдання з бази у JSON-файл. Повертає кількість завдань."""
    tasks = get_tasks(db_path)
    Path(json_path).write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return len(tasks)


def load_exported_tasks(json_path) -> list:
    """Читає JSON-файл. Для пошкодженого файла кидає ValueError."""
    try:
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError("Пошкоджений JSON-файл") from error
    if not isinstance(data, list):
        raise ValueError("JSON-файл має містити список завдань")
    return data


def create_app(db_path="tasks.db", export_path="tasks.json") -> Flask:
    app = Flask(__name__)
    init_db(db_path)

    @app.get("/tasks")
    def list_tasks():
        return jsonify(get_tasks(db_path)), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True)
        title = data.get("title") if isinstance(data, dict) else None
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "Поле title обов'язкове"}), 400

        with closing(get_connection(db_path)) as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title) VALUES (?)", (title.strip(),)
            )
            conn.commit()
            task_id = cursor.lastrowid

        export_tasks(db_path, export_path)
        return jsonify({"id": task_id, "title": title.strip()}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with closing(get_connection(db_path)) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            deleted = cursor.rowcount

        if deleted == 0:
            return jsonify({"error": "Завдання не знайдено"}), 404

        export_tasks(db_path, export_path)
        return jsonify({"deleted": task_id}), 200

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
