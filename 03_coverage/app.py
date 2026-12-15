class Figure:
    FIGURES = ["квадрат", "прямокутник", "трикутник"]

    def __init__(self, figure_type: str, length: int) -> None:
        assert length > 0, "Довжина має бути більшою за 0!"
        assert figure_type in self.FIGURES, "Невідомий тип фігури"
        self.type = figure_type
        self.length = length

    @property
    def get_figure_type(self) -> str:
        return self.type

    @property
    def get_figure_length(self) -> int:
        return self.length

    def get_angles(self) -> list:
        if self.type == "квадрат":
            return [90, 90, 90, 90]
        if self.type == "прямокутник":
            return [90, 90, 90, 90]
        return [60, 60, 60]  # рівносторонній трикутник


def main() -> None:
    figure = Figure("трикутник", 4)
    print(figure.get_angles())


if __name__ == "__main__":  # pragma: no cover
    main()
