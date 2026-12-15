# Звіт до роботи

**Тема:** Тестування з бібліотекою pytest

**Мета роботи:** навчитися писати тести за допомогою `pytest`: параметризація, fixtures, маркери.

## Виконання роботи

### 1. Встановлення та запуск

```bash
pip install pytest
cd example/testing/02_pytest
pytest -v
```

Результат (скорочено):

```
collected 18 items

test_app.py::test_triangle_type PASSED                                   [  5%]
test_app.py::test_square_properties PASSED                               [ 11%]
test_app.py::test_allowed_figure[...] PASSED
test_app.py::test_angles[...] PASSED
test_app.py::test_invalid_figure_type[...] PASSED
test_app.py::test_invalid_length[0] PASSED                               [ 72%]
test_app.py::test_text_file PASSED                                       [100%]

============================== 18 passed in 0.73s ==============================
```

Код: [app.py](app.py), [test_app.py](test_app.py), [conftest.py](conftest.py), [pyproject.toml](pyproject.toml)

### 2. Параметризація та fixtures

1. Параметризований тест для всіх дозволених фігур:

```python
@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure
```

2. Fixture, яка повертає фігуру з довжиною 10, і тест її властивостей:

```python
@pytest.fixture
def square(length):
    return Figure("квадрат", length)

def test_square_properties(square):
    assert square.get_figure_length == 10
```

3. Тести для кожного неправильного типу (`"коло"`, `"ромб"`, `"Квадрат"`, `""`) та довжини (`0`, `-1`, `-100`) через `parametrize` і `pytest.raises(AssertionError)`.

### 3. Маркери, scope та перевірка помилки

1. Маркер `unit` додали до двох тестів і зареєстрували в `pyproject.toml`. Запуск `pytest -m unit -v`:

```
2 passed, 16 deselected in 0.01s
```

2. Fixture зі `scope="module"` використана у двох тестах (`test_allowed_figures_count`, `test_allowed_figures_contains_triangle`), вона створюється один раз на модуль.

3. Навмисно зламали `test_triangle_type` (очікували `"квадрат"` замість `"трикутник"`) і запустили `pytest -x --tb=short`:

```
test_app.py F
E   AssertionError: assert 'трикутник' == 'квадрат'
!!!!!!!!!! stopping after 1 failures !!!!!!!!!!
1 failed in 0.02s
```

Пояснення: `-x` зупинив запуск після першої помилки, тому інші тести не виконувались, а `--tb=short` скоротив traceback до одного місця помилки. Після виправлення тест знову пройшов.

### Різниця між `unittest.TestCase` та функцією pytest

У `unittest` тест це метод класу, що наслідує `TestCase`, а перевірки роблять методами (`assertEqual`, `assertRaises`). У pytest тест це звичайна функція `test_...` зі звичайним `assert`, винятки перевіряються через `pytest.raises`, а підготовку даних замість `setUp` роблять fixtures. Параметризація заміняє `subTest`: кожен набір даних стає окремим тестом.

## Висновок

* ❓ **Що зроблено в роботі:** написали тести для класу `Figure` на pytest з параметризацією, fixtures, маркером `unit` та `scope="module"`.
* ❓ **Чи досягнуто мети роботи:** так.
* ❓ **Які нові знання отримано:** `pytest.raises`, `parametrize`, fixtures та їх залежності, маркери, параметри `-x` і `--tb=short`.
* ❓ **Чи вдалось відповісти на всі питання задані в ході роботи:** так.
* ❓ **Чи вдалося виконати всі завдання:** так.
* ❓ **Чи виникли складності у виконанні завдання:** ні
* ❓ **Чи подобається такий формат здачі роботи (Feedback):** так
* ❓ **Побажання для покращення (Suggestions):** -
