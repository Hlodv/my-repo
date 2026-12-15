# Звіт до роботи

**Тема:** Покриття коду (`coverage.py`, `pytest-cov`)

**Мета роботи:** навчитися вимірювати покриття коду тестами, читати звіт `coverage`, розрізняти покриття рядків і розгалужень, налаштовувати `.coveragerc`, формувати HTML і XML звіти, задавати поріг покриття та перевіряти його в CI.

## Виконання роботи

### Встановлення

```bash
pip install coverage pytest pytest-cov
# або
poetry add --group dev coverage pytest pytest-cov
```

Нижче команди наведені без `poetry run`. Якщо використовуєте poetry, додайте його перед кожною командою.

Код: [app.py](app.py), [test_app.py](test_app.py) (pytest), [test_unittest.py](test_unittest.py) (unittest), [.coveragerc](.coveragerc), [.gitignore](.gitignore), [.github/workflows/tests.yml](.github/workflows/tests.yml)

### Завдання 1. Покриття до і після додавання тестів

Спочатку залишили лише один тест, який перевіряє трикутник:

```python
def test_triangle_angles():
    assert Figure("трикутник", 4).get_angles() == [60, 60, 60]
```

Команди:

```bash
coverage erase
coverage run -m pytest
coverage report -m
```

Результат **до** змін:

```
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      24      7      6      3    67%   12, 16, 20, 22, 27-28, 32
----------------------------------------------------
TOTAL       24      7      6      3    67%
```

**Які рядки були пропущені до змін:**

| Рядок | Що це |
|---|---|
| 12 | властивість `get_figure_type` |
| 16 | властивість `get_figure_length` |
| 20 | `return` для квадрата в `get_angles` |
| 22 | `return` для прямокутника в `get_angles` |
| 27–28 | тіло функції `main` |
| 32 | виклик `main()` під `if __name__ == "__main__"` |

`BrPart = 3` означає три умови, для яких виконано не всі напрямки: `if` для квадрата (рядок 19), `if` для прямокутника (рядок 21) і `if __name__ == "__main__"` (рядок 31). Тест трикутника завжди «проскакує» повз перші два `if`, тому гілки `True` не перевірені.

Після цього додали тести для квадрата, прямокутника і трикутника, а також для властивостей, неправильних даних та `main` (див. [test_app.py](test_app.py)). Результат **після** змін, `pragma` ще не додано (задача 3):

```
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      24      1      6      1    93%   32
----------------------------------------------------
TOTAL       24      1      6      1    93%
```

Залишився лише рядок 32 (виклик `main()` у блоці `if __name__`).

### Завдання 2. Окремі запуски unittest і pytest

Запускали окремо, щоб бачити, який набір сформував звіт. Перед кожним вимірюванням виконували `coverage erase`, щоб результати не змішувались.

**unittest:**

```bash
coverage erase
coverage run -m unittest discover -v
coverage report -m
```

```
test_all_types (test_unittest.TestFigure.test_all_types) ... ok
test_invalid_length (test_unittest.TestFigure.test_invalid_length) ... ok
test_invalid_type (test_unittest.TestFigure.test_invalid_type) ... ok
test_length (test_unittest.TestFigure.test_length) ... ok
test_main (test_unittest.TestFigure.test_main) ... ok
test_rectangle_angles (test_unittest.TestFigure.test_rectangle_angles) ... ok
test_square_angles (test_unittest.TestFigure.test_square_angles) ... ok
test_triangle_angles (test_unittest.TestFigure.test_triangle_angles) ... ok

Ran 8 tests in 0.003s

OK

Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      22      0      4      0   100%
----------------------------------------------------
TOTAL       22      0      4      0   100%
```

**pytest:**

```bash
coverage erase
coverage run -m pytest test_app.py -v
coverage report -m
```

```
collected 11 items

test_app.py::test_square_angles PASSED                                   [  9%]
test_app.py::test_rectangle_angles PASSED                                [ 18%]
test_app.py::test_triangle_angles PASSED                                 [ 27%]
test_app.py::test_allowed_figure[...] PASSED   (3 тести)
test_app.py::test_length PASSED                                          [ 63%]
test_app.py::test_invalid_length[0] PASSED                               [ 72%]
test_app.py::test_invalid_length[-1] PASSED                              [ 81%]
test_app.py::test_invalid_type PASSED                                    [ 90%]
test_app.py::test_main PASSED                                            [100%]

============================== 11 passed in 0.03s ==============================

Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      22      0      4      0   100%
----------------------------------------------------
TOTAL       22      0      4      0   100%
```

Обидва набори окремо дають однакове покриття, 100%. Для `unittest discover` файл `test_app.py` також імпортується, але тестів у ньому для `unittest` немає, бо там звичайні функції.

**Через плагін pytest-cov** (запускає обидва файли одразу):

```bash
pytest --cov=app --cov-branch --cov-report=term-missing -v
```

```
collected 19 items
...
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      22      0      4      0   100%
----------------------------------------------------
TOTAL       22      0      4      0   100%
==================== 19 passed, 5 subtests passed in 0.08s =====================
```

### Завдання 3. Налаштування `.coveragerc`, source та `pragma: no cover`

Файл [.coveragerc](.coveragerc):

```ini
[run]
source = .
branch = true

[report]
omit =
    test_*.py
    */tests/*
    */__init__.py
    */.venv/*
```

- ⭐ **Перевірка `source`.** У всіх таблицях вище лише один рядок `app.py`. Отже, `source = .` охоплює програму, а `omit = test_*.py` прибирає тестові файли зі звіту.
- ⭐ **`pragma: no cover` на точці входу:**

```python
if __name__ == "__main__":  # pragma: no cover
    main()
```

| | Stmts | Miss | Branch | BrPart | Cover | Missing |
|---|---|---|---|---|---|---|
| без `pragma` | 24 | 1 | 6 | 1 | **93%** | 32 |
| з `pragma` | 22 | 0 | 4 | 0 | **100%** | не залишилось |

Після `pragma` блок `if __name__ == "__main__":` повністю виключається зі звіту (на 2 оператори і 2 гілки менше).

- 🔥 **Чому це коректне виключення.** Блок `if __name__ == "__main__"` лише запускає програму з командного рядка. Уся логіка лежить у функції `main`, і вона **покрита** окремим тестом `test_main` (перевіряє вивід `[60, 60, 60]` через `capsys`/`patch`). Тому виключення не приховує жодної важливої логіки, а лише прибирає рядок запуску, який у тестовому середовищі виконувати недоцільно. `pragma` не використовували, щоб штучно підняти відсоток: до виключення важлива логіка вже була протестована, а виключений лише службовий запуск.

### Завдання 4. HTML та XML звіти

```bash
coverage html
coverage xml
```

```
Wrote HTML report to htmlcov/index.html
```

У папці `htmlcov` створились `index.html`, `app_py.html` та службові файли (`style_*.css`, `status.json` тощо). Відкрийте `htmlcov/index.html` у браузері: у таблиці видно відсоток покриття, а в `app_py.html` рядки підсвічені (зелені виконані, червоні ні).

Початок `coverage.xml`:

```xml
<coverage version="7.18.0" lines-valid="22" lines-covered="22" line-rate="1"
          branches-valid="4" branches-covered="4" branch-rate="1">
    <packages>
        <package name="." line-rate="1" branch-rate="1">
            <classes>
                <class name="app.py" filename="app.py" line-rate="1" branch-rate="1">
```

Підсумок для звіту: покриття `app.py` **100%** (22 з 22 операторів, 4 з 4 гілок), непокритих рядків **немає**.

**Для кого який формат:**
- **HTML** для людини: зручно відкрити в браузері й побачити, які саме рядки не виконались.
- **XML** для інструментів: його читають CI-системи та сервіси аналізу покриття (наприклад, Codecov), щоб показувати відсоток покриття в pull request.

### Завдання 5. Поріг покриття

Власний мінімальний поріг: **90%**. Перевірка командою:

```bash
pytest --cov=app --cov-branch --cov-fail-under=90
```

З одним тестом (покриття 67%) перевірка **не пройшла**:

```
ERROR: Coverage failure: total of 67 is less than fail-under=90
FAIL Required test coverage of 90% not reached. Total coverage: 66.67%
1 passed in 0.02s
```

Команда завершилась з ненульовим кодом, тобто CI вважав би це помилкою. Після додавання тестів:

```
Required test coverage of 90% reached. Total coverage: 100.00%
19 passed, 5 subtests passed in 0.07s
```

**Перевірка в CI.** Створили workflow [.github/workflows/tests.yml](.github/workflows/tests.yml), який запускає `pytest --cov=app --cov-branch --cov-report=xml --cov-fail-under=90`, і якщо покриття нижче 90%, крок падає, а статус перевірки стає червоним. Також `coverage.xml` завантажується як артефакт.

```yaml
- name: Run tests with coverage (fails if below 90%)
  run: pytest --cov=app --cov-branch --cov-report=xml --cov-report=term-missing --cov-fail-under=90 -v
```

Локально workflow не запускався (він працює лише на GitHub після push), тож порівняти локальний і CI-звіти треба вже після першого запуску там.

### Завдання 6. Чого coverage не доводить

У тимчасовій копії навмисно зробили помилку: для квадрата `get_angles` повертає `[60, 60, 60, 60]`. Тест лише викликає функцію, нічого не перевіряючи:

```python
def test_calls_only():
    for t in Figure.FIGURES:
        Figure(t, 4).get_angles()  # викликаємо, але нічого не перевіряємо
```

```
1 passed in 0.01s

Name     Stmts   Miss Branch BrPart  Cover   Missing
app.py      24      5      6      1    80%   12, 16, 27-28, 32
```

Тест **пройшов**, хоча в коді помилка. Усі рядки `get_angles` (19–23) покриті: їх немає у стовпці `Missing`. Непокриті 12, 16, 27–28, 32 це властивості та `main`, до яких цей тест не торкався.

Потім додали перевірку очікуваного значення:

```python
def test_square_angles():
    assert Figure("квадрат", 4).get_angles() == [90, 90, 90, 90]
```

```
E       assert [60, 60, 60, 60] == [90, 90, 90, 90]
FAILED test_strong.py::test_square_angles
1 failed, 1 passed in 0.02s
```

Тепер помилку знайдено, хоча відсоток покриття **не змінився** (80%).

**Висновок:** перший тест лише гарантує, що код не падає, а другий гарантує, що результат правильний. 100% line coverage не означає відсутності помилок, бо покриття показує лише те, що рядок **виконався**, а не те, що результат **перевірено**. Тест без `assert` покриває код, але нічого не доводить.

### Файл `.gitignore`

Щоб не комітити службові файли, додали [.gitignore](.gitignore):

```
__pycache__/
.coverage
htmlcov/
.pytest_cache/
coverage.xml
```

### Різниця між покриттям рядків і розгалужень

**Line coverage** показує, чи виконувався рядок хоча б раз. **Branch coverage** показує, чи пройшли тести **кожен напрямок** умовного переходу (і `True`, і `False`). Наприклад, один тест із трикутником виконує рядок `if self.type == "квадрат":`, тому рядок вважається покритим, але гілка «умова істинна» не перевірена. Саме тому в таблиці є стовпець `BrPart` (частково покриті переходи).

## Висновок

* ❓ **Що зроблено в роботі:** виміряли покриття коду за допомогою `coverage` та `pytest-cov`, порівняли покриття до і після додавання тестів (67% → 100%), окремо запустили набори `unittest` і `pytest`, налаштували `.coveragerc`, використали `pragma: no cover` для точки входу, створили HTML і XML звіти, задали поріг 90% та додали його перевірку в CI, показали на прикладі, що покриття не доводить правильність.
* ❓ **Чи досягнуто мети роботи:** так.
* ❓ **Які нові знання отримано:** як читати таблицю `coverage report -m` (`Stmts`, `Miss`, `Branch`, `BrPart`, `Missing`); різниця між line і branch coverage; навіщо `coverage erase`; налаштування `source` та `omit`; коли доречний `pragma: no cover`; призначення HTML і XML звітів; `--cov-fail-under`.
* ❓ **Чи вдалось відповісти на всі питання задані в ході роботи:** так.
* ❓ **Чи вдалося виконати всі завдання:** так, усі завдання ⭐ та 🔥 виконано. Workflow для CI створено, але на GitHub його ще не запускали.
* ❓ **Чи виникли складності у виконанні завдання:** ні
* ❓ **Чи подобається такий формат здачі роботи (Feedback):** так
* ❓ **Побажання для покращення (Suggestions):** -
