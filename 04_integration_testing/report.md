# Звіт до роботи

**Тема:** Інтеграційне тестування (Flask, SQLite, JSON-файл)

**Мета роботи:** навчитися писати інтеграційні тести, які перевіряють спільну роботу вебмаршруту, бази даних SQLite та файлової системи без mock-об'єктів, використовуючи тимчасові ресурси.

## Виконання роботи

### Підготовка та запуск

```bash
cd example/testing/04_integration_testing
pip install flask pytest
# або
poetry add --group dev flask pytest

pytest -v
pytest test_app.py::test_create_task -v
```

Код: [app.py](app.py), [test_app.py](test_app.py), [.gitignore](.gitignore)

### Як влаштований застосунок

Користувач надсилає HTTP-запит → маршрут Flask перевіряє дані → завдання зберігається в SQLite → список завдань експортується в JSON-файл.

| Функція / маршрут | Призначення |
|---|---|
| `init_db(db_path)` | створює таблицю `tasks` у SQLite |
| `get_tasks(db_path)` | читає завдання з бази |
| `export_tasks(db_path, json_path)` | записує завдання у JSON-файл |
| `load_exported_tasks(json_path)` | читає JSON-файл, для пошкодженого кидає `ValueError` |
| `GET /tasks` | повертає список завдань (`200`) |
| `POST /tasks` | створює завдання (`201`), без `title` повертає `400` |
| `DELETE /tasks/<int:task_id>` | видаляє завдання (`200`), якщо його немає, повертає `404` |

### Тимчасові ресурси замість mock

У тестах база та JSON-файл створюються в тимчасовій папці через fixture `tmp_path`. Mock-об'єкти для бази чи файлів не використовуються: застосунок працює зі справжніми SQLite і файловою системою, але в окремій папці, яку pytest видаляє автоматично.

```python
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
```

`app.test_client()` це тестовий клієнт Flask: запити виконуються без запуску справжнього сервера. Після запуску тестів у робочій папці не з'явилось `tasks.db`, тобто робоча база не зачіпається:

```
__pycache__
app.py
test_app.py
```

### Результат виконання тестів

`pytest -v`:

```
collected 17 items

test_app.py::test_init_db_creates_table PASSED                           [  5%]
test_app.py::test_get_tasks_empty PASSED                                 [ 11%]
test_app.py::test_create_task PASSED                                     [ 17%]
test_app.py::test_get_tasks_returns_created PASSED                       [ 23%]
test_app.py::test_two_tasks_order_in_db PASSED                           [ 29%]
test_app.py::test_create_task_without_title PASSED                       [ 35%]
test_app.py::test_create_task_invalid_title[empty] PASSED                [ 41%]
test_app.py::test_create_task_invalid_title[spaces] PASSED               [ 47%]
test_app.py::test_create_task_invalid_title[number] PASSED               [ 52%]
test_app.py::test_create_task_invalid_title[wrong_field] PASSED          [ 58%]
test_app.py::test_create_task_not_json PASSED                            [ 64%]
test_app.py::test_delete_task PASSED                                     [ 70%]
test_app.py::test_delete_missing_task PASSED                             [ 76%]
test_app.py::test_export_empty_list PASSED                               [ 82%]
test_app.py::test_export_ukrainian_text PASSED                           [ 88%]
test_app.py::test_load_corrupted_json PASSED                             [ 94%]
test_app.py::test_load_json_not_a_list PASSED                            [100%]

============================== 17 passed in 0.16s ==============================
```

`pytest test_app.py::test_create_task -v`:

```
collected 1 item

test_app.py::test_create_task PASSED                                     [100%]

============================== 1 passed in 0.01s ===============================
```

### Які компоненти взаємодіють у тестах

| Тест | Компоненти |
|---|---|
| `test_init_db_creates_table` | `init_db` ↔ SQLite |
| `test_get_tasks_empty`, `test_get_tasks_returns_created` | HTTP (`GET`) ↔ Flask-маршрут ↔ SQLite |
| `test_create_task` | HTTP (`POST`) ↔ Flask-маршрут ↔ SQLite ↔ експорт ↔ JSON-файл |
| `test_two_tasks_order_in_db` | два `POST` ↔ SQLite ↔ JSON-файл (порядок записів) |
| `test_create_task_without_title`, `test_create_task_invalid_title[...]`, `test_create_task_not_json` | HTTP ↔ валідація в маршруті ↔ SQLite (перевіряємо, що в базу нічого не потрапило) |
| `test_delete_task`, `test_delete_missing_task` | HTTP (`DELETE`) ↔ маршрут ↔ SQLite ↔ експорт ↔ JSON-файл |
| `test_export_empty_list`, `test_export_ukrainian_text` | `export_tasks` ↔ SQLite ↔ файлова система |
| `test_load_corrupted_json`, `test_load_json_not_a_list` | `load_exported_tasks` ↔ файлова система |

### Перевірки HTTP-відповіді, SQLite та JSON-файла

Тест `test_create_task` перевіряє весь ланцюжок від запиту до збережених даних:

```python
def test_create_task(client, db_path, json_path):
    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    # 1. HTTP-відповідь
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    # 2. фактичний запис у SQLite
    assert db_rows(db_path) == [(1, "Вивчити pytest")]
    # 3. експорт у JSON-файл
    assert read_json(json_path) == [{"id": 1, "title": "Вивчити pytest"}]
```

Дані з бази читаються напряму через `sqlite3` (допоміжна функція `db_rows`), а не через застосунок, тому перевіряється саме фактичний запис у таблиці. Статуси, які перевіряються: `200` (`GET`, `DELETE`), `201` (`POST`), `400` (неправильні дані) та `404` (видалення неіснуючого завдання).

### Додаткові завдання

- ⭐ **Порожній список і пошкоджений JSON.** `test_export_empty_list` перевіряє, що для порожньої бази в файл записується `[]`. `test_load_corrupted_json` записує у файл `{це не json` і перевіряє, що `load_exported_tasks` кидає `ValueError`.
- ⭐ **Два завдання та порядок у базі.** `test_two_tasks_order_in_db`: після двох `POST` у таблиці `[(1, "Перше"), (2, "Друге")]`, у JSON-файлі той самий порядок.
- ⭐ **POST без `title`.** `test_create_task_without_title`: статус `400`, у відповіді є `error`, у базі порожньо, а файл `tasks.json` не створюється. Додатково (через `parametrize`) перевірили порожній рядок, пробіли, число замість рядка, інше поле та запит не у форматі JSON.
- 🔥 **`DELETE /tasks/<int:task_id>`.** Додали маршрут і тест `test_delete_task`: створюються два завдання, видаляється друге, і тест перевіряє статус `200`, що в SQLite лишилось лише перше, і що в JSON-файлі теж лише перше:

```python
response = client.delete("/tasks/2")
assert response.status_code == 200
assert db_rows(db_path) == [(1, "Залишити")]
assert read_json(json_path) == [{"id": 1, "title": "Залишити"}]
```

Тест `test_delete_missing_task` перевіряє `404` для неіснуючого `id` і те, що база не змінилась.

### Юніт-тест та інтеграційний тест

- **Юніт-тест** перевіряє одну функцію ізольовано (залежності підміняються mock).
- **Інтеграційний тест** перевіряє спільну роботу кількох компонентів: тут Flask-маршрут, SQLite і файлову систему.
- **Системний тест** перевіряє програму майже так, як її використовує кінцевий користувач (наприклад, із запущеним сервером).

Тести цієї роботи інтеграційні: вони проходять шлях від HTTP-запиту до даних у базі та файлі й нічого не підміняють.

## Висновок

* ❓ **Що зроблено в роботі:** протестували Flask-застосунок із SQLite та експортом у JSON: перевірили маршрути `GET`, `POST`, `DELETE`, запис у базу, експорт у файл, неправильні дані, порожній список і пошкоджений JSON. Додали маршрут `DELETE /tasks/<int:task_id>`.
* ❓ **Чи досягнуто мети роботи:** так, мету досягнуто: навчились писати інтеграційні тести з тимчасовими ресурсами.
* ❓ **Які нові знання отримано:** тестовий клієнт Flask, fixture `tmp_path` для тимчасової бази та файлів, перевірка не лише HTTP-відповіді, а й фактичного запису в SQLite та файл, різниця між юніт-, інтеграційним та системним тестом.
* ❓ **Чи вдалось відповісти на всі питання задані в ході роботи:** так.
* ❓ **Чи вдалося виконати всі завдання:** так, усі завдання ⭐ та 🔥 виконано.
* ❓ **Чи виникли складності у виконанні завдання:** ні
* ❓ **Чи подобається такий формат здачі роботи (Feedback):** так
* ❓ **Побажання для покращення (Suggestions):** -
