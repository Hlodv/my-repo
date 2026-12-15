# Звіт до роботи

**Тема:** Загальне тестування та юніт-тести (`assert`, `unittest`, `subTest`, `unittest.mock`)

**Мета роботи:** навчитися перевіряти дані за допомогою `assert` і `raise ValueError`, писати юніт-тести з використанням `unittest`, перевіряти граничні дані та винятки, застосовувати `subTest` і `mock.patch`.

## Виконання роботи

### Результати виконання завдання 1. Перевірка введеного числа

1. Створили функцію `check_number`, яка перевіряє число за допомогою `assert`.
2. Для правильного введення (`5`) програма вивела `5`.
3. Для неправильного введення (`-1`) програма зупинилась з `AssertionError` і повідомленням «Число має бути більшим за нуль!».
4. Навчились: `assert` вимикається запуском `python -O`, тому для перевірки введення користувача краще використовувати `raise ValueError`.

Код: [check_number.py](check_number.py)

```python
def check_number(number):
    assert number > 0, "Число має бути більшим за нуль!"
    return number
```

Результат (`python check_number.py`):

```
5
Traceback (most recent call last):
  File "check_number.py", line 8, in <module>
    print(check_number(-1))
  File "check_number.py", line 2, in check_number
    assert number > 0, "Число має бути більшим за нуль!"
AssertionError: Число має бути більшим за нуль!
```

### Результати виконання завдання 2. Клас Figure і тести

1. Відкрили `app.py`, створили кілька об'єктів `Figure` і вручну перевірили `get_figure_type` та `get_figure_length`.
2. Ознайомились з тестами у `test.py` і запустили їх.
3. Додали метод `get_angles` (для квадрата й прямокутника `[90, 90, 90, 90]`, для трикутника `[60, 60, 60]`) та тести для нього.
4. Додали тести для нульової довжини, від'ємної довжини та невідомого типу фігури (`AssertionError`).
5. Додали тести з `subTest` для всіх типів `Figure` і для кількох довжин.

Код: [app.py](app.py), [test.py](test.py)

Команди запуску:

```bash
cd example/testing/01_general_and_unittest
python test.py
python -m unittest -v
```

Результат виконання тестів:

```
test_all_types (__main__.TestFigure.test_all_types) ... ok
test_angles_rectangle (__main__.TestFigure.test_angles_rectangle) ... ok
test_angles_square (__main__.TestFigure.test_angles_square) ... ok
test_angles_triangle (__main__.TestFigure.test_angles_triangle) ... ok
test_figure_length (__main__.TestFigure.test_figure_length) ... ok
test_figure_lengths (__main__.TestFigure.test_figure_lengths) ... ok
test_figure_type (__main__.TestFigure.test_figure_type) ... ok
test_invalid_figure (__main__.TestFigure.test_invalid_figure) ... ok
test_invalid_length (__main__.TestFigure.test_invalid_length) ... ok
test_negative_length (__main__.TestFigure.test_negative_length) ... ok
test_unknown_type (__main__.TestFigure.test_unknown_type) ... ok
test_zero_length (__main__.TestFigure.test_zero_length) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.000s

OK
```

**Тест, який спочатку не проходив.** Щоб показати, як тест знаходить помилку, у методі `get_angles` тимчасово змінили останній рядок на `return [90, 90, 90]`. Тест `test_angles_triangle` впав:

```
test_angles_triangle (__main__.TestFigure.test_angles_triangle) ... FAIL

======================================================================
FAIL: test_angles_triangle (__main__.TestFigure.test_angles_triangle)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "test.py", line 43, in test_angles_triangle
    self.assertEqual([60, 60, 60], angles)
AssertionError: Lists differ: [60, 60, 60] != [90, 90, 90]

First differing element 0:
60
90

----------------------------------------------------------------------
Ran 12 tests in 0.001s

FAILED (failures=1)
```

Після виправлення на `return [60, 60, 60]` усі 12 тестів пройшли (див. результат вище, `OK`).

### Результати виконання завдання 3. Підрахунок голосних

1. Створили функцію `count_vowels`, яка рахує голосні українського алфавіту (великі й малі).
2. Написали тести: звичайне слово, великі літери, рядок без голосних.
3. Додали тести для порожнього рядка, рядка з цифрами та рядка з українськими літерами (`ї`, `є`).

Код: [vowels.py](vowels.py), [test_vowels.py](test_vowels.py)

```bash
python -m unittest test_vowels -v
```

```
test_digits (test_vowels.TestCountVowels.test_digits) ... ok
test_digits_and_letters (test_vowels.TestCountVowels.test_digits_and_letters) ... ok
test_empty (test_vowels.TestCountVowels.test_empty) ... ok
test_no_vowels (test_vowels.TestCountVowels.test_no_vowels) ... ok
test_simple (test_vowels.TestCountVowels.test_simple) ... ok
test_ukrainian_letters (test_vowels.TestCountVowels.test_ukrainian_letters) ... ok
test_uppercase (test_vowels.TestCountVowels.test_uppercase) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

### Результати виконання завдання 4. Функція з `input()` та `patch`

1. Створили функцію `ask_number`, яка читає число з `input()` і перевіряє, що воно більше нуля.
2. За допомогою `@patch("builtins.input", return_value="5")` підмінили введення користувача, тож тест не чекає ручного вводу.
3. Перевірили три випадки: правильне число, від'ємне число (`AssertionError`) і текст замість числа (`ValueError`).

Код: [input_utils.py](input_utils.py), [test_input.py](test_input.py)

```bash
python -m unittest test_input -v
```

```
test_negative (test_input.TestAskNumber.test_negative) ... ok
test_not_a_number (test_input.TestAskNumber.test_not_a_number) ... ok
test_valid (test_input.TestAskNumber.test_valid) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

### Пояснення `subTest` та `mock` на власному прикладі

**subTest.** У тесті `test_all_types` цикл перевіряє всі три типи фігур в одному методі. Якщо впаде один тип, звіт покаже, який саме (`figure_type='трикутник'`), а решта типів усе одно перевіряться. Без `subTest` тест зупинився б на першій помилці.

**mock.** У `test_input.py` декоратор `patch("builtins.input")` замінює справжній `input` на підроблений, який одразу повертає задане значення. Завдяки цьому тест не залежить від користувача, виконується автоматично й щоразу дає однаковий результат. `mock_input.assert_called_once_with("Введіть число: ")` додатково перевіряє, що функція викликала `input` один раз із правильним запитом.

## Висновок

* ❓ **Що зроблено в роботі:** створили перевірку числа через `assert`, написали юніт-тести для класу `Figure` (звичайні, граничні та неправильні дані), додали метод `get_angles` з тестами, реалізували підрахунок голосних і функцію з `input()` з тестами через `patch`.
* ❓ **Чи досягнуто мети роботи:** так, мету досягнуто: навчились писати та запускати юніт-тести за допомогою `unittest`.
* ❓ **Які нові знання отримано:** різниця між `assert` і `raise ValueError`; структура тесту (`setUp`, `assertEqual`, `assertRaises`); `subTest` для кількох наборів даних; `mock.patch` для підміни `input`.
* ❓ **Чи вдалось відповісти на всі питання задані в ході роботи:** так.
* ❓ **Чи вдалося виконати всі завдання:** так, усі завдання ⭐ та 🔥 виконано.
* ❓ **Чи виникли складності у виконанні завдання:** спочатку було незрозуміло, як `patch` підміняє `input` і чому тест не чекає введення з клавіатури.
* ❓ **Чи подобається такий формат здачі роботи (Feedback):** так, зручно, що звіт у Markdown, а код лежить поруч і на нього є посилання.
* ❓ **Побажання для покращення (Suggestions):** додати більше прикладів з `mock` та завдання на `setUpClass` і `tearDownClass`.
