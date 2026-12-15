def ask_number() -> int:
    value = input("Введіть число: ")
    number = int(value)
    assert number > 0, "Число має бути більшим за нуль!"
    return number
