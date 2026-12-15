import pytest
from app import Figure, main


@pytest.fixture
def square():
    return Figure("квадрат", 10)


def test_square_angles(square):
    assert square.get_angles() == [90, 90, 90, 90]


def test_rectangle_angles():
    assert Figure("прямокутник", 4).get_angles() == [90, 90, 90, 90]


def test_triangle_angles():
    angles = Figure("трикутник", 4).get_angles()
    assert angles == [60, 60, 60]
    assert sum(angles) == 180


@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).get_figure_type == figure


def test_length(square):
    assert square.get_figure_length == 10


@pytest.mark.parametrize("length", [0, -1])
def test_invalid_length(length):
    with pytest.raises(AssertionError):
        Figure("квадрат", length)


def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 5)


def test_main(capsys):
    main()
    assert capsys.readouterr().out == "[60, 60, 60]\n"
