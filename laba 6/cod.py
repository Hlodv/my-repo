import requests
from datetime import datetime


PACKAGES = ["requests", "flask", "numpy", "pandas", "pillow", "django", "fastapi"]


def get_package_info(package_name: str) -> dict:
    """Отримує інформацію про пакет з PyPI API."""
    url = f"https://pypi.org/pypi/{package_name}/json"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def print_package_info(info: dict) -> None:
    """Виводить інформацію про пакет у форматованому вигляді."""
    pkg = info["info"]
    name = pkg["name"]
    version = pkg["version"]
    summary = pkg["summary"] or "—"
    author = pkg.get("author") or pkg.get("author_email") or "—"
    license_ = pkg.get("license") or "—"
    requires_python = pkg.get("requires_python") or "будь-яка"

    print(f"\n  {'Пакет:':<18} {name}")
    print(f"  {'Версія:':<18} {version}")
    print(f"  {'Опис:':<18} {summary[:60]}")
    print(f"  {'Автор:':<18} {author[:40]}")
    print(f"  {'Ліцензія:':<18} {license_}")
    print(f"  {'Python:':<18} {requires_python}")
    print(f"  {'-'*50}")


def main():
    print("=" * 60)
    print(f"  PyPI Package Explorer")
    print(f"  {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    print("=" * 60)
    print(f"\n  Отримуємо інформацію про {len(PACKAGES)} пакетів з pypi.org...\n")
    print("-" * 60)

    success = 0
    for pkg_name in PACKAGES:
        try:
            data = get_package_info(pkg_name)
            print_package_info(data)
            success += 1
        except requests.exceptions.HTTPError as e:
            print(f"  {pkg_name}: HTTP помилка — {e}")
        except requests.exceptions.RequestException as e:
            print(f"  {pkg_name}: помилка з'єднання — {e}")

    print(f"\n  Успішно отримано: {success}/{len(PACKAGES)} пакетів")
    print("=" * 60)
    print("\nДжерело: PyPI JSON API (https://pypi.org/)")


if __name__ == "__main__":
    main()
