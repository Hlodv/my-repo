import json
import sqlite3
from contextlib import closing

import pytest

from app import create_app, export_tasks, init_db, load_exported_tasks


# ---------- допоміжні функції та fixtures ----------

def db_rows(db_path):
    """Читає таблицю tasks напряму з SQLite (повз застосунок)."""
    with closing(sqlite3.connect(db_path)) as conn:
        return conn.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()


def read_json(json_path):
    with open(json_path, encoding="utf-8") as file:
        return json.load(file)


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def json_path(tmp_path):
    return tmp_path / "tasks.json"


@pytest.fixture
def client(db_path, json_path):
    app = create_app(db_path, json_path)
    app.config["TESTING"] = True
    return app.test_client()


# ---------- база даних ----------

def test_init_db_creates_table(db_path):
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    assert ("tasks",) in tables


# ---------- вебзастосунок + база + файл ----------

def test_get_tasks_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client, db_path, json_path):
    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    # 1. HTTP-відповідь
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    # 2. фактичний запис у SQLite
    assert db_rows(db_path) == [(1, "Вивчити pytest")]
    # 3. експорт у JSON-файл
    assert read_json(json_path) == [{"id": 1, "title": "Вивчити pytest"}]


def test_get_tasks_returns_created(client):
    client.post("/tasks", json={"title": "Завдання"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == [{"id": 1, "title": "Завдання"}]


def test_two_tasks_order_in_db(client, db_path, json_path):
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    assert db_rows(db_path) == [(1, "Перше"), (2, "Друге")]
    assert [t["title"] for t in read_json(json_path)] == ["Перше", "Друге"]


def test_create_task_without_title(client, db_path, json_path):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
    assert "error" in response.get_json()
    assert db_rows(db_path) == []          # у базу нічого не потрапило
    assert not json_path.exists()          # файл не створювався


@pytest.mark.parametrize(
    "payload",
    [{"title": ""}, {"title": "   "}, {"title": 123}, {"name": "інше поле"}],
    ids=["empty", "spaces", "number", "wrong_field"],
)
def test_create_task_invalid_title(client, db_path, payload):
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400
    assert db_rows(db_path) == []


def test_create_task_not_json(client, db_path):
    response = client.post("/tasks", data="просто текст")
    assert response.status_code == 400
    assert db_rows(db_path) == []


# ---------- DELETE ----------

def test_delete_task(client, db_path, json_path):
    client.post("/tasks", json={"title": "Залишити"})
    client.post("/tasks", json={"title": "Видалити"})

    response = client.delete("/tasks/2")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 2}
    assert db_rows(db_path) == [(1, "Залишити")]               # видалено з бази
    assert read_json(json_path) == [{"id": 1, "title": "Залишити"}]  # і з JSON


def test_delete_missing_task(client, db_path):
    client.post("/tasks", json={"title": "Єдине"})
    response = client.delete("/tasks/999")
    assert response.status_code == 404
    assert db_rows(db_path) == [(1, "Єдине")]                  # база не змінилась


# ---------- файли ----------

def test_export_empty_list(db_path, json_path):
    init_db(db_path)
    count = export_tasks(db_path, json_path)
    assert count == 0
    assert read_json(json_path) == []


def test_export_ukrainian_text(db_path, json_path):
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute("INSERT INTO tasks (title) VALUES (?)", ("Купити хліб",))
        conn.commit()
    export_tasks(db_path, json_path)
    assert "Купити хліб" in json_path.read_text(encoding="utf-8")


def test_load_corrupted_json(json_path):
    json_path.write_text("{це не json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_exported_tasks(json_path)


def test_load_json_not_a_list(json_path):
    json_path.write_text('{"title": "не список"}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_exported_tasks(json_path)
