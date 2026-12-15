# Звіт до роботи

**Тема:** Автоматизація за допомогою GitHub Actions

**Мета роботи:** навчитися налаштовувати CI у GitHub Actions: створювати Workflow з шаблону та вручну, запускати його за подією, вручну з параметрами та за розкладом (cron), використовувати кілька Workflow, завдань (jobs) і умов (`if`), додавати бейджі зі статусом, підключати звіт покриття до Codecov.

## Виконання роботи

### 1. Workflow з шаблону Python application

1. У репозиторії відкрили вкладку **Actions**, знайшли шаблон **Python application** і натиснули **Configure**.
2. У змінній `name` задали власну назву Workflow, решту залишили без змін і закомітили файл (**Commit changes**).
3. Переконались, що у вкладці **Actions** з'явився новий Workflow.

Що робить шаблонний Workflow на кожному кроці:

| Крок | Що робить |
|---|---|
| `on: push / pull_request` | запускає Workflow при кожному push та pull request у гілку `main` |
| `permissions: contents: read` | дає Workflow лише право читати вміст репозиторію |
| `actions/checkout` | завантажує код репозиторію на віртуальну машину |
| `actions/setup-python` | встановлює потрібну версію Python |
| Install dependencies | оновлює `pip` і встановлює пакети (`flake8`, `pytest`, а також залежності з `requirements.txt`, якщо файл є) |
| Lint with flake8 | перевіряє код лінтером: помилки синтаксису та невизначені імена зупиняють Workflow |
| Test with pytest | запускає тести через `pytest` |

Скріншот Workflow, створеного з шаблону:

![Workflow з шаблону](pictures/template.png)

### 2. Редагування Workflow: запуск власного коду

Змінили шаблон: залишили встановлення Python, додали крок, який запускає програму з попередньої роботи, і кроки з тестами всіх лабораторних. Кожну роботу запускаємо у власній папці через `working-directory`, бо в різних роботах однакові імена файлів `app.py` і `test_app.py`.

Файл: [.github/workflows/python-app.yml](.github/workflows/python-app.yml)

```yaml
- name: Run Python
  working-directory: 03_coverage
  run: python app.py

- name: Test lab 02 (pytest)
  working-directory: 02_pytest
  run: python -m pytest -v
```

Результат запуску: усі кроки завдання `build` виконались успішно (зелені галочки), крок `Run Python` вивів `[60, 60, 60]`.

![Результат Python application](pictures/python_app.png)

### 3. Ручний запуск, параметри та cron

Файли: [.github/workflows/manual.yml](.github/workflows/manual.yml), [.github/workflows/schedule.yml](.github/workflows/schedule.yml)

**Ручний запуск з вхідним параметром** (`workflow_dispatch`). Передаємо параметр `name` (за замовчуванням `Executer`):

```yaml
on:
  workflow_dispatch:
    inputs:
      name:
        description: "Ім'я для привітання"
        default: "Executer"
        type: string
```

Запуск: вкладка **Actions** → **Manual workflow** → **Run workflow** → ввести значення `name`.

![Ручний запуск з параметром](pictures/manual_inputs.png)

**Запуск за розкладом** (`schedule`). Обрали щосереди о 14:00:

```yaml
on:
  schedule:
    - cron: "0 14 * * 3"
```

Розшифровка `0 14 * * 3`: хвилина `0`, година `14`, будь-який день місяця, будь-який місяць, день тижня `3` (середа). Час за UTC, тобто 14:00 UTC це 16:00 за київським часом узимку (UTC+2). Розклад перевіряли на [crontab.guru](https://crontab.guru/). Workflow за розкладом виконали один раз, щоб не витрачати безкоштовні хвилини, після чого рядок `schedule` можна видалити або закоментувати.

Результат: Workflow запустили один раз вручну (`workflow_dispatch`) 15.12.2026 о 10:49 UTC, щоб не витрачати безкоштовні хвилини. Розклад `0 14 * * 3` налаштований на щосереди о 14:00 UTC. У логу кроку `Print time` видно дату й час запуску.

![Запуск за розкладом](pictures/schedule.png)

### 4. Кілька Workflow

У папці `.github/workflows/` лежать три файли, кожен з яких є окремим Workflow зі своєю назвою (`name`):

| Файл | Назва Workflow | Призначення |
|---|---|---|
| `python-app.yml` | Python application | CI: запуск програми та тестів усіх робіт |
| `manual.yml` | Manual workflow | ручний запуск з параметром, два завдання, умови |
| `schedule.yml` | Scheduled workflow | запуск за розкладом |

Скріншот вкладки Actions з усіма Workflow:

![Усі Workflow у вкладці Actions](pictures/workflows.png)

### 5. Декілька завдань (jobs)

У `manual.yml` описані два завдання: `name_one` («Run first Job») і `name_two` («Run Second Job»). Друге завдання має `needs: name_one`, тому стартує лише після успішного завершення першого.

```yaml
jobs:
  name_one:
    name: Run first Job
    ...
  name_two:
    name: Run Second Job
    needs: name_one
    ...
```

Скріншот з результатами виконання завдань:

![Два завдання у Manual workflow](pictures/jobs.png)

### 6. Умови виконання (`if`)

**Умова для кроку.** Привітання виконується лише тоді, коли передано ім'я, відмінне від `Executer`. Інакше виконується інший крок:

```yaml
- name: Send greeting
  if: inputs.name != 'Executer'
  env:
    USER_NAME: ${{ inputs.name }}
  run: echo "Hello $USER_NAME"

- name: Name was not passed
  if: inputs.name == 'Executer'
  run: echo "Ім'я не передано, привітання пропущено"
```

**Умова для завдання.** Друге завдання виконується лише тоді, коли параметр `run_tests` дорівнює `true`:

```yaml
name_two:
  needs: name_one
  if: inputs.run_tests
```

Параметр `name` передається через змінну середовища `env`, а не вставляється прямо в `run`, бо так безпечніше: значення користувача не інтерпретується як частина команди.

Перевірка двох сценаріїв:

- `name = Executer` (за замовчуванням): крок `Send greeting` пропущено, виконано `Name was not passed`.

![Умова if, ім'я за замовчуванням](pictures/if_conditions_1.png)

- `name = Vitalik`: виконано `Send greeting`, у виводі `Hello Vitalik`, а `Name was not passed` пропущено.

![Умова if, передано ім'я](pictures/if_conditions_2.png)

### 7. Баджі та статуси

У вкладці **Actions** обрали Workflow, натиснули `...` → **Create status badge** та скопіювали Markdown-код. Вставили в першу стрічку `README.md`. Код бейджів для мого репозиторію `Hlodv/my-repo`:

```markdown
[![Manual workflow](https://github.com/Hlodv/my-repo/actions/workflows/manual.yml/badge.svg)](https://github.com/Hlodv/my-repo/actions/workflows/manual.yml)

[![Python application](https://github.com/Hlodv/my-repo/actions/workflows/python-app.yml/badge.svg)](https://github.com/Hlodv/my-repo/actions/workflows/python-app.yml)
```

Зелений бейдж означає, що останній запуск пройшов успішно, червоний означає помилку.

![Бейджі в README](pictures/badges.png)

### 8. Інтеграція з Codecov (додатково)

1. Увійшли на [codecov.io](https://about.codecov.io/) через акаунт GitHub та додали репозиторій.
2. У Workflow додали крок, який встановлює пакети, запускає тести з покриттям і формує `coverage.xml`:

```yaml
- name: Test lab 03 (coverage)
  working-directory: 03_coverage
  run: python -m pytest --cov=app --cov-branch --cov-report=xml --cov-fail-under=90 -v

- name: Upload Coverage to Codecov
  uses: codecov/codecov-action@v5
  with:
    files: 03_coverage/coverage.xml
    token: ${{ secrets.CODECOV_TOKEN }}
    fail_ci_if_error: false
```

3. Токен із Codecov додали в **Settings → Secrets and variables → Actions → New repository secret** під назвою `CODECOV_TOKEN`.
4. Бадж покриття скопіювали з Codecov (**Settings → Badges & Graph**) та вставили в `README.md`.

Результат: << ВІДПОВІСТИ: кроки виконались / бадж показує N% >>

![Codecov](pictures/codecov.png)

## Висновок

* ❓ **Що зроблено в роботі:** створили Workflow з шаблону Python application, змінили його для запуску власного коду і тестів усіх попередніх робіт, налаштували ручний запуск з параметром, запуск за розкладом (cron), створили три окремі Workflow, два завдання з залежністю `needs`, умови `if` для кроку та завдання, додали бейджі статусу та крок для Codecov.
* ❓ **Чи досягнуто мети роботи:** << так / частково >>
* ❓ **Які нові знання отримано:** структура файлу Workflow (`on`, `jobs`, `steps`), тригери `push`, `workflow_dispatch` і `schedule`, синтаксис cron, `working-directory`, `needs`, `if`, секрети репозиторію, бейджі статусу.
* ❓ **Чи вдалось відповісти на всі питання задані в ході роботи:** << так >>
* ❓ **Чи вдалося виконати всі завдання:** << так / які ні >>
* ❓ **Чи виникли складності у виконанні завдання:** << своїми словами >>
* ❓ **Чи подобається такий формат здачі роботи (Feedback):** << своїми словами >>
* ❓ **Побажання для покращення (Suggestions):** << своїми словами >>
