import pytest
from app import Figure


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    """Фігура-квадрат з довжиною 10 (залежить від fixture length)."""
    return Figure("квадрат", length)
