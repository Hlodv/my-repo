import math
from google.adk.agents.llm_agent import Agent


def calculate_rectangle_area(width: float, height: float) -> float:
    """
    Обчислює площу прямокутника.

    Args:
        width: ширина прямокутника
        height: висота прямокутника

    Returns:
        float: площа прямокутника
    """
    return width * height


def calculate_circle_area(radius: float) -> float:
    """
    Обчислює площу кола.

    Args:
        radius: радіус кола

    Returns:
        float: площа кола
    """
    return math.pi * radius ** 2


def calculate_cube_volume(side: float) -> float:
    """
    Обчислює об'єм куба.

    Args:
        side: довжина ребра куба

    Returns:
        float: об'єм куба
    """
    return side ** 3


def calculate_cylinder_volume(radius: float, height: float) -> float:
    """
    Обчислює об'єм циліндра.

    Args:
        radius: радіус основи циліндра
        height: висота циліндра

    Returns:
        float: об'єм циліндра
    """
    return math.pi * radius ** 2 * height


root_agent = Agent(
    model='gemini-2.5-flash',
    name='math_agent',
    description="Виконує математичні обчислення геометричних фігур.",
    instruction="""
    Ти експертний математичний асистент який допомагає з обчисленнями.
    У тебе є інструменти для обчислення:
    - площі прямокутника
    - площі кола
    - об'єму куба
    - об'єму циліндра
    Використовуй ці інструменти коли потрібно виконати розрахунки.
    Відповідай українською мовою та поясни хід обчислень.
    """,
    tools=[
        calculate_rectangle_area,
        calculate_circle_area,
        calculate_cube_volume,
        calculate_cylinder_volume,
    ],
)
