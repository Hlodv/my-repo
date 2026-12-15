import pytest
from app import Figure


@pytest.fixture(scope="module")
def allowed_figures():
    return Figure.FIGURES


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path
    path.unlink()


@pytest.mark.unit
def test_triangle_type():
    triangle = Figure("трикутник", 4)
    assert triangle.type == "трикутник"


@pytest.mark.unit
def test_square_properties(square):
    assert square.get_figure_type == "квадрат"
    assert square.get_figure_length == 10
    assert square.get_angles() == [90, 90, 90, 90]


@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure


@pytest.mark.parametrize(
    "figure, angles",
    [
        ("квадрат", [90, 90, 90, 90]),
        ("прямокутник", [90, 90, 90, 90]),
        ("трикутник", [60, 60, 60]),
    ],
)
def test_angles(figure, angles):
    assert Figure(figure, 3).get_angles() == angles


@pytest.mark.parametrize("figure", ["коло", "ромб", "Квадрат", ""])
def test_invalid_figure_type(figure):
    with pytest.raises(AssertionError):
        Figure(figure, 5)


@pytest.mark.parametrize("length", [0, -1, -100])
def test_invalid_length(length):
    with pytest.raises(AssertionError):
        Figure("квадрат", length)


def test_allowed_figures_count(allowed_figures):
    assert len(allowed_figures) == 3


def test_allowed_figures_contains_triangle(allowed_figures):
    assert "трикутник" in allowed_figures


def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"
