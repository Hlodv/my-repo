"""
Варіант 5 — Агент конвертації валют
Демонстрація всіх 4 парадигм ООП:
  - Абстракція:   клас Asset з абстрактним методом get_value_uah()
  - Наслідування: CurrencyAsset та CryptoAsset успадковують Asset
  - Інкапсуляція: приватні атрибути __rate_to_uah та __assets
  - Поліморфізм:  Portfolio.total_value_uah() викликає get_value_uah() для різних типів
"""

from abc import ABC, abstractmethod
from random import randint
from google.adk.agents import Agent


# ──────────────────────────────────────────────
# 1. Абстракція: абстрактний базовий клас Asset
# ──────────────────────────────────────────────
class Asset(ABC):
    """Абстрактний фінансовий актив."""

    def __init__(self, name: str, amount: float) -> None:
        self.name = name
        self.amount = amount

    @abstractmethod
    def get_value_uah(self) -> float:
        """Повертає вартість активу в гривнях."""
        ...

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, amount={self.amount})"


# ──────────────────────────────────────────────
# 2. Наслідування + Інкапсуляція: CurrencyAsset
# ──────────────────────────────────────────────
class CurrencyAsset(Asset):
    """Фіатна валюта з фіксованим курсом до UAH."""

    def __init__(self, name: str, amount: float, rate_to_uah: float) -> None:
        super().__init__(name, amount)
        self.__rate_to_uah = rate_to_uah  # інкапсуляція: приватний атрибут

    # Геттер (властивість) — єдиний спосіб зчитати курс зовні
    @property
    def rate(self) -> float:
        return self.__rate_to_uah

    def get_value_uah(self) -> float:  # поліморфізм
        return self.amount * self.__rate_to_uah


# ──────────────────────────────────────────────
# 3. Наслідування + Поліморфізм: CryptoAsset
# ──────────────────────────────────────────────
class CryptoAsset(Asset):
    """Криптовалюта з волатильністю курсу."""

    # Базові курси до UAH для підтримуваних криптовалют
    BASE_RATES: dict[str, float] = {
        "BTC": 3_800_000.0,
        "ETH": 200_000.0,
        "USDT": 41.5,
    }

    def __init__(self, name: str, amount: float) -> None:
        super().__init__(name, amount)
        if name not in self.BASE_RATES:
            raise ValueError(f"Невідома криптовалюта: {name}. Підтримуються: {list(self.BASE_RATES)}")

    def get_value_uah(self) -> float:  # поліморфізм + власна логіка
        base = self.BASE_RATES[self.name]
        volatile_rate = base + randint(-500, 500)
        return self.amount * volatile_rate


# ──────────────────────────────────────────────
# 4. Інкапсуляція + Поліморфізм: Portfolio
# ──────────────────────────────────────────────
class Portfolio:
    """Портфель фінансових активів."""

    def __init__(self) -> None:
        self.__assets: list[Asset] = []  # інкапсуляція: приватний список

    def add(self, asset: Asset) -> None:
        """Додає актив до портфеля."""
        self.__assets.append(asset)

    def total_value_uah(self) -> float:
        """Сумарна вартість усіх активів у гривнях.
        Поліморфізм: викликає get_value_uah() для кожного типу активу.
        """
        return sum(asset.get_value_uah() for asset in self.__assets)

    @property
    def assets(self) -> list[Asset]:
        return list(self.__assets)  # повертаємо копію, щоб захистити внутрішній стан


# ──────────────────────────────────────────────
# Фіксовані курси до UAH
# ──────────────────────────────────────────────
RATES_TO_UAH: dict[str, float] = {
    "UAH": 1.0,
    "USD": 41.5,
    "EUR": 45.0,
    "GBP": 52.0,
    "BTC": 3_800_000.0,
    "ETH": 200_000.0,
    "USDT": 41.5,
}


# ──────────────────────────────────────────────
# Інструмент (tool) для AI-агента
# ──────────────────────────────────────────────
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """
    Конвертує суму між валютами через гривню як базову одиницю.

    Args:
        amount: сума для конвертації
        from_currency: вихідна валюта (USD, EUR, GBP, BTC, ETH, USDT, UAH)
        to_currency: цільова валюта (USD, EUR, GBP, BTC, ETH, USDT, UAH)

    Returns:
        Словник з результатом конвертації та деталями курсу.
    """
    from_upper = from_currency.strip().upper()
    to_upper = to_currency.strip().upper()

    if from_upper not in RATES_TO_UAH:
        return {"error": f"Невідома вихідна валюта: {from_currency}. Підтримуються: {list(RATES_TO_UAH)}"}
    if to_upper not in RATES_TO_UAH:
        return {"error": f"Невідома цільова валюта: {to_currency}. Підтримуються: {list(RATES_TO_UAH)}"}

    # Використовуємо OOP-класи: Portfolio + CurrencyAsset
    portfolio = Portfolio()
    source_asset = CurrencyAsset(from_upper, amount, RATES_TO_UAH[from_upper])
    portfolio.add(source_asset)

    value_in_uah = portfolio.total_value_uah()  # поліморфний виклик
    target_rate = RATES_TO_UAH[to_upper]
    result = value_in_uah / target_rate

    cross_rate = RATES_TO_UAH[from_upper] / target_rate

    return {
        "from": from_upper,
        "to": to_upper,
        "amount": amount,
        "result": round(result, 6),
        "rate": round(cross_rate, 6),
        "value_uah": round(value_in_uah, 2),
        "description": (
            f"{amount} {from_upper} = {round(value_in_uah, 2)} UAH "
            f"→ {round(result, 4)} {to_upper} "
            f"(курс: 1 {from_upper} = {round(cross_rate, 4)} {to_upper})"
        ),
    }


# ──────────────────────────────────────────────
# Визначення AI-агента
# ──────────────────────────────────────────────
root_agent = Agent(
    name="currency_converter_agent",
    model="gemini-2.0-flash",
    description=(
        "Фінансовий консультант з обміну валют. "
        "Конвертує суми між фіатними валютами та криптовалютами, "
        "пояснює поточні курси та розраховує вартість у гривнях."
    ),
    instruction=(
        "Ти — досвідчений фінансовий консультант компанії 'ФінансПро'. "
        "Твоя спеціалізація — конвертація валют та пояснення обмінних курсів. "
        "\n\n"
        "Підтримувані валюти: USD (41.5 грн), EUR (45.0 грн), GBP (52.0 грн), "
        "UAH, BTC (3 800 000 грн), ETH (200 000 грн), USDT (41.5 грн). "
        "\n\n"
        "Правила роботи:\n"
        "1. Для будь-якої конвертації ОБОВ'ЯЗКОВО використовуй інструмент convert_currency.\n"
        "2. Після отримання результату чітко поясни: скільки вихідної валюти, "
        "   який курс через гривню, і скільки виходить цільової валюти.\n"
        "3. Завжди зазначай, що курси є орієнтовними та можуть відрізнятися від ринкових.\n"
        "4. Відповідай ВИКЛЮЧНО українською мовою, у ввічливому та професійному тоні.\n"
        "5. Якщо запитують про непідтримувану валюту — повідомляй про це та пропонуй альтернативи."
    ),
    tools=[convert_currency],
)
