# Теоретичні питання — Варіант 5

---

## Питання 1. Композиція vs Успадкування в ООП

### Визначення

**Успадкування** — механізм, за яким клас-нащадок отримує атрибути й методи класу-батька, розширюючи або перевизначаючи їх. Відношення **"є" (is-a)**: `ExpressPackage` є `Package`.

**Композиція** — клас містить екземпляри інших класів як атрибути, делегуючи їм частину поведінки. Відношення **"має" (has-a)**: `Portfolio` має список `Asset`.

**Агрегація** — різновид композиції, де частини можуть існувати незалежно від цілого (наприклад, `Order` агрегує `Customer`, а не "поглинає" його).

---

### Коли обирати успадкування

1. **Істинне відношення is-a**: `CurrencyAsset` справді є `Asset`, і ця заміна семантично правильна (принцип підстановки Ліскова).
2. **Потреба в поліморфізмі**: виклик `get_value_uah()` через базове посилання має по-різному поводитися залежно від конкретного типу.
3. **Спільна абстракція**: кілька класів мають гарантувати єдиний контракт (абстрактний клас або інтерфейс).

```python
# Правильне успадкування — CurrencyAsset IS-A Asset
class CurrencyAsset(Asset):
    def get_value_uah(self) -> float:
        return self.amount * self.__rate_to_uah
```

---

### Коли обирати композицію / агрегацію

1. **Відношення has-a**: `Portfolio` **має** список активів — не є активом сам по собі.
2. **Зміна поведінки під час виконання**: поведінку можна замінити, підставивши інший об'єкт-компонент (патерн Strategy).
3. **Уникнення "крихкого базового класу"**: зміна базового класу при успадкуванні може непередбачено зламати нащадків.
4. **Множинні ролі**: клас може бути одночасно, наприклад, `Serializable` і `Loggable` — простіше скласти з кількох маленьких об'єктів, ніж вибудовувати складну ієрархію.
5. **Висока зв'язаність при наслідуванні**: підклас залежить від внутрішньої реалізації батьків; композиція розриває цю залежність.

```python
# Правильна композиція — Portfolio HAS-A list of Assets
class Portfolio:
    def __init__(self):
        self.__assets: list[Asset] = []  # композиція

    def total_value_uah(self) -> float:
        return sum(a.get_value_uah() for a in self.__assets)
```

---

### Практичне правило

> **"Надавай перевагу композиції над успадкуванням"** (GoF, Design Patterns).

Використовуй успадкування лише тоді, коли **замінюваність (LSP) дотримана** і ієрархія не перевищує 2–3 рівнів. В усіх інших випадках — композиція або агрегація дають більш гнучкий, тестований і підтримуваний код.

---

## Питання 2. Обробка винятків, логування та перенаправлення вводу/виводу

### 2.1 Обробка винятків (Exceptions)

Python використовує ієрархію винятків з базовим класом `BaseException`. Системний підхід передбачає кілька рівнів:

**Рівень 1 — Конкретні винятки для доменних помилок:**
```python
class CurrencyNotFoundError(ValueError):
    """Невідома або непідтримувана валюта."""
    def __init__(self, currency: str, supported: list):
        super().__init__(f"Валюта '{currency}' не підтримується. Доступні: {supported}")
        self.currency = currency
```

**Рівень 2 — Контекстні менеджери та ланцюжки:**
```python
try:
    result = convert_currency(amount, from_cur, to_cur)
except CurrencyNotFoundError as e:
    logger.warning("Спроба конвертації невідомої валюти: %s", e.currency)
    raise  # re-raise для зовнішнього оброблення
except ZeroDivisionError as e:
    raise ValueError("Курс валюти не може дорівнювати нулю") from e  # chaining
finally:
    audit_log.record(amount, from_cur, to_cur)  # завжди виконується
```

**Рівень 3 — Контекстний менеджер для ресурсів:**
```python
class DatabaseSession:
    def __enter__(self): ...
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.rollback() if exc_type else self.commit()
        return False  # виняток не пригнічується
```

**Ключові принципи:**
- Ловити лише конкретні типи винятків (не `except Exception` без потреби)
- Не ігнорувати (`pass`) у блоці `except` без логування
- Використовувати `raise ... from ...` для збереження контексту
- Документувати, які винятки може кидати метод (`Raises:` у docstring)

---

### 2.2 Логування подій (Logging)

Python надає модуль `logging` з ієрархічною системою логерів:

```python
import logging
import logging.handlers

# Налаштування один раз на рівні застосунку
def setup_logging(level: int = logging.INFO) -> None:
    logger = logging.getLogger("finance_app")
    logger.setLevel(level)

    # Форматтер з контекстом
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Консольний обробник
    console = logging.StreamHandler()
    console.setFormatter(fmt)

    # Ротаційний файловий обробник
    file_handler = logging.handlers.RotatingFileHandler(
        "app.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)

    logger.addHandler(console)
    logger.addHandler(file_handler)

# Використання в класах
logger = logging.getLogger("finance_app.portfolio")

class Portfolio:
    def add(self, asset: Asset) -> None:
        self.__assets.append(asset)
        logger.debug("Додано актив: %r, поточна к-сть: %d", asset, len(self.__assets))

    def total_value_uah(self) -> float:
        total = sum(a.get_value_uah() for a in self.__assets)
        logger.info("Розраховано вартість портфеля: %.2f UAH", total)
        return total
```

**Рівні логування та їх призначення:**

| Рівень | Коли використовувати |
|---|---|
| `DEBUG` | Детальна діагностична інформація для розробника |
| `INFO` | Підтвердження нормальної роботи системи |
| `WARNING` | Незвична ситуація, але програма продовжує працювати |
| `ERROR` | Серйозна проблема; частина функціональності не працює |
| `CRITICAL` | Критична помилка; зупинка системи |

---

### 2.3 Перенаправлення вводу/виводу

Python дозволяє замінювати `sys.stdin`, `sys.stdout`, `sys.stderr` під час виконання:

```python
import sys
import io
from contextlib import redirect_stdout, redirect_stderr

# Контекстний менеджер (рекомендований спосіб)
buffer = io.StringIO()
with redirect_stdout(buffer):
    print("Цей текст піде у буфер, не в консоль")
captured = buffer.getvalue()

# Перенаправлення stderr у файл для помилок
with open("errors.log", "w", encoding="utf-8") as err_file:
    with redirect_stderr(err_file):
        risky_operation()
```

**OOP-підхід — власний потік для аудиту:**
```python
class AuditStream(io.TextIOBase):
    """Потік, що пише одночасно у консоль та файл."""
    def __init__(self, filename: str):
        self._file = open(filename, "a", encoding="utf-8")

    def write(self, text: str) -> int:
        sys.__stdout__.write(text)   # оригінальна консоль
        self._file.write(text)
        return len(text)

    def close(self):
        self._file.close()
        super().close()

# Встановлення кастомного потоку
sys.stdout = AuditStream("audit.log")
```

---

## Питання 3. Рефакторинг ООП-коду та Code Smells

### Визначення рефакторингу

**Рефакторинг** — процес покращення внутрішньої структури коду без зміни його зовнішньої поведінки. Мета: підвищити читабельність, знизити складність, полегшити розширення та тестування.

Ключова властивість: **поведінка системи не змінюється**, тести залишаються зеленими до і після рефакторингу.

---

### Основні Code Smells та способи їх усунення

#### 1. God Object (Клас-монстр)
Клас, що знає і робить забагато — порушення SRP (Single Responsibility Principle).

```python
# ❌ До рефакторингу
class CurrencyManager:
    def convert(self): ...
    def save_to_db(self): ...
    def send_email(self): ...
    def generate_pdf_report(self): ...
    def validate_user(self): ...

# ✅ Після: розбити на спеціалізовані класи
class CurrencyConverter: ...
class ReportGenerator: ...
class NotificationService: ...
```

#### 2. Long Method (Довгий метод)
Метод, що виконує кілька незалежних дій. Ознака: складно дати одну коротку назву.

```python
# ❌ 80-рядковий метод process_order()
# ✅ Виділити: validate_order(), calculate_cost(), notify_client()
```

#### 3. Primitive Obsession (Захоплення примітивами)
Використання `float`, `str` замість доменних об'єктів.

```python
# ❌ До
def convert(amount: float, currency: str) -> float: ...

# ✅ Після — Value Object з валідацією
class Money:
    def __init__(self, amount: float, currency: str):
        if amount < 0: raise ValueError("Сума не може бути від'ємною")
        ...
```

#### 4. Shotgun Surgery (Вистріл дробом)
Одна логічна зміна вимагає правок у багатьох місцях — ознака відсутності єдиного місця відповідальності.

```python
# ❌ Курс USD прописаний у 5 різних файлах
# ✅ Централізований RATES_TO_UAH словник в одному місці
```

#### 5. Feature Envy (Заздрість до можливостей)
Метод більше використовує дані іншого класу, ніж власні — натяк перемістити його.

```python
# ❌ Метод у Portfolio постійно лізе у внутрішності Asset
# ✅ Логіка розрахунку належить самому Asset через get_value_uah()
```

#### 6. Inappropriate Intimacy (Зайва близькість)
Два класи занадто залежать від внутрішніх деталей одне одного — порушення інкапсуляції.

#### 7. Duplicate Code (Дублювання коду)
Одна й та сама логіка в кількох місцях — виділити в метод або базовий клас.

---

### Системний підхід до рефакторингу

1. **Написати тести** перед рефакторингом (або переконатися, що вони є)
2. **Малі кроки**: один рефакторинг за раз, після кожного — запуск тестів
3. **Керуватися принципами SOLID**:
   - S — Single Responsibility
   - O — Open/Closed
   - L — Liskov Substitution
   - I — Interface Segregation
   - D — Dependency Inversion
4. **Інструменти**: `pylint`, `flake8`, `mypy` (статичний аналіз), `radon` (метрики складності)
5. **Фіксувати в системі контролю версій** кожен значущий крок

> **Висновок**: рефакторинг — це не переписування, а безперервне "прибирання" коду. Регулярний рефакторинг запобігає накопиченню технічного боргу та робить систему масштабованою та придатною для командної роботи.
