from abc import ABC, abstractmethod
from random import randint

# ============================================================
# АБСТРАКЦІЯ — базовий абстрактний клас
# ============================================================
class Item(ABC):
    def __init__(self, name: str, health: int = 500):
        self.name = name
        self.health = health

    @abstractmethod
    def attack(self, another_item):
        pass


# ============================================================
# НАСЛІДУВАННЯ + ІНКАПСУЛЯЦІЯ — клас Sword
# ============================================================
class Sword(Item):
    def __init__(self, name: str, attack_power: int):
        super().__init__(name=name)
        self.__attack_power = attack_power   # приватний атрибут (інкапсуляція)
        self._sharp = 0                      # захищений атрибут

    def attack(self, another_item: Item):
        current_attack = self.__attack_power + self._sharp + randint(0, 10)
        another_item.health -= current_attack
        return (f"Завдаємо удару мечем {self.name} та наносимо {current_attack} шкоди. "
                f"У {another_item.name} залишилось здоров'я: {another_item.health}")

    @property
    def get_attack_power(self):
        return f"Атака меча {self.name}: {self.__attack_power + self._sharp} одиниць"

    def sharpening(self):
        """Заточення меча — збільшує бонус до атаки на 1"""
        self._sharp += 1
        return f"Меч {self.name} заточено! Бонус атаки: +{self._sharp}"


# ============================================================
# НАСЛІДУВАННЯ + ІНКАПСУЛЯЦІЯ — клас Axe
# ============================================================
class Axe(Item):
    def __init__(self, name: str, attack_power: int):
        super().__init__(name=name)
        self.__attack_power = attack_power
        self._sharp = 0

    def attack(self, another_item: Item):
        current_attack = self.__attack_power + randint(0, 20)
        another_item.health -= current_attack
        return (f"Завдаємо удару сокирою {self.name} та наносимо {current_attack} шкоди. "
                f"У {another_item.name} залишилось здоров'я: {another_item.health}")

    @property
    def get_attack_power(self):
        return f"Атака сокири {self.name}: {self.__attack_power + self._sharp} одиниць"

    def sharpen(self):
        """Підсилення сокири — збільшує бонус атаки"""
        bonus = randint(3, 7)
        self.__attack_power += bonus
        return f"Сокира {self.name} підсилена! Атака зросла на {bonus}"


# ============================================================
# ⭐ НОВИЙ КЛАС — Bow (Лук) з range_power та reload()
# ============================================================
class Bow(Item):
    def __init__(self, name: str, attack_power: int, range_power: int = 5):
        super().__init__(name=name)
        self.__attack_power = attack_power
        self._range_power = range_power   # параметр дальності

    def attack(self, another_item: Item):
        # Формула: attack_power + randint(5, 15) + range_power
        current_attack = self.__attack_power + randint(5, 15) + self._range_power
        another_item.health -= current_attack
        return (f"Пускаємо стрілу з лука {self.name} та наносимо {current_attack} шкоди. "
                f"У {another_item.name} залишилось здоров'я: {another_item.health}")

    @property
    def get_attack_power(self):
        return f"Атака лука {self.name}: {self.__attack_power + self._range_power} одиниць"

    def reload(self):
        """Перезарядка — збільшує дальність на 1"""
        self._range_power += 1
        return f"Лук {self.name} перезаряджено! Дальність: {self._range_power}"


# ============================================================
# Допоміжні функції
# ============================================================
WEAPON_NAMES = {
    'sword': 'Меч',
    'axe':   'Сокира',
    'bow':   'Лук'
}

def create_weapon(weapon_type: str, name: str):
    """Фабрична функція — створює зброю за типом"""
    if weapon_type == 'sword':
        return Sword(name, attack_power=randint(85, 105))
    elif weapon_type == 'axe':
        return Axe(name, attack_power=randint(88, 100))
    elif weapon_type == 'bow':
        return Bow(name, attack_power=randint(75, 90), range_power=5)
    else:
        raise ValueError(f"Невідомий тип зброї: {weapon_type}")


def choose_weapon() -> tuple:
    """Дає гравцю вибрати зброю з трьох варіантів"""
    print("\n=== ВИБІР ЗБРОЇ ===")
    print("1. Меч  — стабільна атака + заточення")
    print("2. Сокира — випадкова потужна атака + підсилення")
    print("3. Лук  — атака з дальністю + перезарядка")

    while True:
        choice = input("\nВибери зброю (1/2/3): ").strip()
        if choice == '1':
            return 'sword', 'Ескалібур'
        elif choice == '2':
            return 'axe', 'Кратос'
        elif choice == '3':
            return 'bow', 'Шепіт'
        else:
            print("Введи 1, 2 або 3.")


def choose_action(weapon) -> str:
    """Гравець обирає дію залежно від типу зброї"""
    print("\n--- Твій хід ---")
    print("1. Атакувати")

    if isinstance(weapon, Sword):
        print("2. Заточити меч (+1 до атаки)")
    elif isinstance(weapon, Axe):
        print("2. Підсилити сокиру (+3..7 до атаки)")
    elif isinstance(weapon, Bow):
        print("2. Перезарядити лук (+1 до дальності)")

    while True:
        action = input("Дія (1/2): ").strip()
        if action in ('1', '2'):
            return action
        print("Введи 1 або 2.")


def enemy_turn(enemy_weapon, player_weapon):
    """Хід ворога — випадково атакує або підсилюється"""
    if randint(1, 3) == 1:
        # Ворог підсилюється
        if isinstance(enemy_weapon, Sword):
            msg = enemy_weapon.sharpening()
        elif isinstance(enemy_weapon, Axe):
            msg = enemy_weapon.sharpen()
        else:
            msg = enemy_weapon.reload()
        print(f"  [Ворог] {msg}")
    else:
        print(f"  [Ворог] {enemy_weapon.attack(player_weapon)}")


def print_status(player, enemy):
    """Виводить поточний стан здоров'я обох бійців"""
    print(f"\n{'='*50}")
    print(f"  {player.name:<20} HP: {max(0, player.health)}")
    print(f"  {enemy.name:<20} HP: {max(0, enemy.health)}")
    print(f"{'='*50}")


# ============================================================
# ГОЛОВНА ЛОГІКА ГРИ
# ============================================================
def main():
    print("╔══════════════════════════════════╗")
    print("║   ООП-ГРА: ПОКРОКОВІ БОЇ        ║")
    print("╚══════════════════════════════════╝")

    # ⭐ Гравець обирає зброю
    player_type, player_name = choose_weapon()
    player_weapon = create_weapon(player_type, player_name)

    # ⭐ Ворог обирається випадково з решти двох типів
    enemy_options = [t for t in ('sword', 'axe', 'bow') if t != player_type]
    enemy_type = enemy_options[randint(0, 1)]
    enemy_names = {'sword': 'Тінь', 'axe': 'Громобій', 'bow': 'Дозорець'}
    enemy_weapon = create_weapon(enemy_type, enemy_names[enemy_type])

    print(f"\nТвоя зброя: {player_weapon.name} ({WEAPON_NAMES[player_type]})")
    print(f"Ворог:      {enemy_weapon.name} ({WEAPON_NAMES[enemy_type]})")
    print(player_weapon.get_attack_power)

    turn = 1
    while True:
        print(f"\n{'─'*50}")
        print(f"  ХІД {turn}")
        print_status(player_weapon, enemy_weapon)

        # ⭐ Покроковий вибір дії гравцем
        action = choose_action(player_weapon)

        if action == '1':
            print(f"\n  [Ти]   {player_weapon.attack(enemy_weapon)}")
        else:
            if isinstance(player_weapon, Sword):
                print(f"\n  [Ти]   {player_weapon.sharpening()}")
            elif isinstance(player_weapon, Axe):
                print(f"\n  [Ти]   {player_weapon.sharpen()}")
            elif isinstance(player_weapon, Bow):
                print(f"\n  [Ти]   {player_weapon.reload()}")

        # Перевірка перемоги
        if enemy_weapon.health <= 0:
            print_status(player_weapon, enemy_weapon)
            print(f"\n🏆 ПЕРЕМОГА! {player_weapon.name} переміг {enemy_weapon.name}!")
            break

        # Хід ворога
        enemy_turn(enemy_weapon, player_weapon)

        # Перевірка поразки
        if player_weapon.health <= 0:
            print_status(player_weapon, enemy_weapon)
            print(f"\n💀 ПОРАЗКА! {enemy_weapon.name} переміг {player_weapon.name}.")
            break

        turn += 1

    print("\nДякую за гру!")


if __name__ == "__main__":
    main()
