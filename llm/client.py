
from gigachat.exceptions import ServerError
from gigachat.models import Chat, Messages, MessagesRole
import time
import httpx
from pathlib import Path

from gigachat import GigaChat
from config.settings import Config


class LLMUnavailableError(Exception):
    """
    Ошибка временной недоступности языковой модели.
    """
    pass


def get_model_settings():
    """
    Возвращает настройки языковой модели.
    """

    return {
        "model": Config.GIGACHAT_MODEL,
        "scope": Config.GIGACHAT_SCOPE
    }


def get_llm_response(prompt):
    """
    Отправляет запрос в GigaChat с повторными попытками.
    """

    credentials = Config.GIGACHAT_CREDENTIALS
    settings = get_model_settings()

    scope = settings["scope"]
    model = settings["model"]

    if not credentials:
        raise ValueError("Не найден ключ GigaChat в файле .env")

    for attempt in range(Config.LLM_MAX_RETRIES):
        try:
            with GigaChat(
                credentials=credentials,
                scope=scope,
                model=model,
                timeout=Config.LLM_TIMEOUT,
                ca_bundle_file=str(
                    Path(__file__).resolve().parent.parent
                    / "certs"
                    / "Russian_Trusted_Root_CA.cer"
                ),
                verify_ssl_certs=True,
            ) as giga:

                payload = Chat(
                    model=model,
                    messages=[
                        Messages(
                            role=MessagesRole.SYSTEM,
                            content=prompt["system"]
                        ),
                        Messages(
                            role=MessagesRole.USER,
                            content=prompt["user"]
                        )
                    ]
                )

                response = giga.chat(payload)

                if (
                    not response.choices
                    or not response.choices[0].message
                    or not response.choices[0].message.content
                ):
                    raise LLMUnavailableError(
                        "GigaChat вернул пустой ответ"
                    )

                return response.choices[0].message.content.strip()

        except (
            httpx.TimeoutException,
            httpx.NetworkError,
            ServerError
        ) as error:

            if attempt == Config.LLM_MAX_RETRIES - 1:
                raise LLMUnavailableError(
                    "GigaChat временно недоступен"
                ) from error

            delay = 2 ** attempt
            time.sleep(delay)
