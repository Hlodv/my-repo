def check_number(number):
    assert number > 0, "Число має бути більшим за нуль!"
    return number


if __name__ == "__main__":
    print(check_number(5))
    print(check_number(-1))
