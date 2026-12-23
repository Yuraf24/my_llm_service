import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Основные настройки проекта.
    """

    GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")

    GIGACHAT_SCOPE = os.getenv(
        "GIGACHAT_SCOPE",
        "GIGACHAT_API_PERS"
    )

    GIGACHAT_MODEL = os.getenv(
        "GIGACHAT_MODEL",
        "GigaChat-2"
    )

    CACHE_TTL = 600

    LLM_TIMEOUT = 30

    LLM_MAX_RETRIES = 3