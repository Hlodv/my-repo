import logging
import datetime
from google.adk.agents.llm_agent import Agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_current_time(city: str) -> dict:
    """
    Повертає поточний час у вказаному місті.

    Args:
        city: назва міста

    Returns:
        dict: інформація про час у вказаному місті
    """
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    logger.info(f"get_current_time викликано для міста: {city}")
    return {
        "status": "success",
        "city": city,
        "time": current_time,
    }


root_agent = Agent(
    model='gemini-2.5-flash',
    name='time_agent',
    description="Повідомляє поточний час у вказаному місті.",
    instruction=(
        "Ти корисний асистент, який повідомляє поточний час у містах. "
        "Використовуй функцію 'get_current_time' для цього. "
        "Відповідай українською мовою та використовуй подачу часу у форматі HH:MM:SS."
    ),
    tools=[get_current_time],
)
