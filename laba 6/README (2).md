# Звіт про Виконання Лабораторної Роботи №6 
## Тема: Віртуальні середовища Python

## Мета роботи:
Навчитись працювати з віртуальними середовищами Python, встановлювати сторонні бібліотеки та використовувати інструменти pip, pipenv та poetry

### 🧑‍🎓 Виконав:
* **Ім'я:** Віталій Глод
* **Група:** КН-32
* **Дата:** 25.05.2026

## 💻 Виконання Роботи

### 1. Основи роботи з pip

Встановлені бібліотеки на комп'ютері:
```
Package            Version
------------------ ---------
certifi            2024.8.30
charset-normalizer 3.3.2
colorama           0.4.6
idna               3.10
pip                24.3.1
requests           2.32.3
setuptools         75.1.0
urllib3            2.2.3
```

Робота з бібліотекою requests:
```python
>>> import requests
>>> requests.__version__
'2.32.3'
>>> r = requests.get('https://google.com')
>>> r.status_code
200
>>> exit()
```

Результат команд pip show / pip install / pip uninstall:
```
$ pip show requests
Name: requests
Version: 2.32.3
Summary: Python HTTP for Humans.
Location: C:\Python313\Lib\site-packages
Requires: certifi, charset-normalizer, idna, urllib3

$ pip install requests==2.1
Successfully installed requests-2.1.0

$ pip show requests
Name: requests
Version: 2.1.0

$ pip uninstall requests
Successfully uninstalled requests-2.1.0
```

### 2. Бібліотека jikanpy (бонус)
```
Епізод 1 з назвою: Cruelty має оцінку 4.51
Епізод 2 з назвою: Distant Memories має оцінку 4.42
Епізод 3 з назвою: The Forest of Temptation має оцінку 4.38
...
```

### 3. Робота у віртуальному середовищі (venv)

Результат `pip show requests` після деактивації:
```
WARNING: Package(s) not found: requests
```
Пояснення: після `deactivate` команда виконується поза середовищем, тому бібліотека не знайдена — вона встановлена лише всередині `my_env`.

Папки які потрібно додати до `.gitignore`:
```
my_env/
__pycache__/
*.pyc
```

Запуск програми через Visual Studio: VS Code автоматично розпізнав середовище `my_env` та запропонував використати його як інтерпретатор. Програма успішно запустилась, статус відповіді: `200`.

### 4. Робота з Pipenv

Доступні команди pipenv:
```
check      Checks for PyUp Safety security vulnerabilities
clean      Uninstalls all packages not specified in Pipfile.lock
graph      Displays currently-installed dependency graph information
install    Installs provided packages and adds them to Pipfile
lock       Generates Pipfile.lock
open       View a given module in your editor
run        Spawns a command installed into the virtualenv
shell      Spawns a shell within the virtualenv
sync       Installs all packages specified in Pipfile.lock
uninstall  Uninstalls a provided package and removes it from Pipfile
update     Runs lock, then sync
```

Вміст файлів:
- `Pipfile` — список залежностей проекту з версіями та джерелом (PyPI)
- `Pipfile.lock` — зафіксовані точні версії всіх залежностей включно з транзитивними, для точного відтворення середовища

Запуск програми з requests:
```
b'<!DOCTYPE html><html>...'
b'  <head>'
b'    <title>httpbin.org</title>'
...
```

Результат flake8:
```
$ pipenv run flake8 .
./requests_test.py:3:1: E302 expected 2 blank lines, got 1
./requests_test.py:7:80: E501 line too long (82 > 79 characters)

# Після виправлення:
$ pipenv run flake8 .
(немає виводу — помилок не знайдено)
```

Результат перевірки вразливостей:
```
$ pipenv check --scan
No known security vulnerabilities found!
```

### 5. Змінні середовища

Результат без активації середовища:
```
KeyError: 'IT_TEST'
```
Змінна `IT_TEST` недоступна поза віртуальним середовищем, тому виникає помилка.

### 6. Робота з Poetry

Результат команд:
```
$ poetry show
requests 2.32.3 Python HTTP for Humans.

$ poetry show --tree
requests 2.32.3 Python HTTP for Humans.
├── certifi >=2017.4.17
├── charset-normalizer >=2,<4
├── idna >=2.5,<4
└── urllib3 >=1.21.1,<3
```

Програма створена за допомогою AI:
```python
import requests

def get_joke():
    url = "https://official-joke-api.appspot.com/random_joke"
    response = requests.get(url)
    joke = response.json()
    print(f"Setup: {joke['setup']}")
    print(f"Punchline: {joke['punchline']}")

if __name__ == "__main__":
    get_joke()
```

Результат запуску:
```
Setup: Why don't scientists trust atoms?
Punchline: Because they make up everything!
```

## Висновок
Що зроблено: Вивчено роботу з pip, venv, pipenv та poetry для управління залежностями та ізоляції Python проектів.

Чи досягнуто мети: Так, мета досягнута. Всі інструменти для роботи з віртуальними середовищами відпрацьовані на практиці.

Нові знання: Навчився ізолювати залежності проекту та розумію різницю між pip, pipenv та poetry.

Складності: -

Feedback: -

Suggestions: -
