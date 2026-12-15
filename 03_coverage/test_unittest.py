import unittest
from unittest.mock import patch
from io import StringIO

from app import Figure, main


class TestFigure(unittest.TestCase):
    def test_square_angles(self):
        self.assertEqual([90, 90, 90, 90], Figure("квадрат", 10).get_angles())

    def test_rectangle_angles(self):
        self.assertEqual([90, 90, 90, 90], Figure("прямокутник", 4).get_angles())

    def test_triangle_angles(self):
        angles = Figure("трикутник", 4).get_angles()
        self.assertEqual([60, 60, 60], angles)
        self.assertEqual(180, sum(angles))

    def test_all_types(self):
        for figure_type in Figure.FIGURES:
            with self.subTest(figure_type=figure_type):
                self.assertEqual(figure_type, Figure(figure_type, 1).get_figure_type)

    def test_length(self):
        self.assertEqual(10, Figure("квадрат", 10).get_figure_length)

    def test_invalid_length(self):
        for length in (0, -1):
            with self.subTest(length=length):
                with self.assertRaises(AssertionError):
                    Figure("квадрат", length)

    def test_invalid_type(self):
        with self.assertRaises(AssertionError):
            Figure("коло", 5)

    def test_main(self):
        with patch("sys.stdout", new_callable=StringIO) as out:
            main()
        self.assertEqual("[60, 60, 60]\n", out.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
