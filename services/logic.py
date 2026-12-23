from llm.prompt import build_prompt
from llm.client import (
    get_llm_response,
    get_model_settings,
    LLMUnavailableError
)
from cache.memory_cache import get_cache, set_cache
import hashlib
import json
import logging

def create_cache_key(prompt):
    """
    Создаёт уникальный ключ кеша на основе запроса и настроек модели.
    """

    settings = get_model_settings()

    cache_data = {
        "user": prompt["user"],
        "system": prompt["system"],
        "model": settings["model"],
        "scope": settings["scope"]
    }

    cache_string = json.dumps(
        cache_data,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        cache_string.encode("utf-8")
    ).hexdigest()

def process_message(message):
    """
    Обрабатывает сообщение пользователя через GigaChat с кешированием.
    """

    # Формируем prompt
    prompt = build_prompt(message)

    # Создаём ключ кеша
    cache_key = create_cache_key(prompt)

    # Проверяем кеш
    cached_response = get_cache(cache_key)

    if cached_response is not None:
        return cached_response

    try:
        # Отправляем запрос в GigaChat
        response = get_llm_response(prompt)

        # Сохраняем ответ в кеше
        set_cache(cache_key, response)

        return response

    except LLMUnavailableError:
        logging.exception("Не удалось получить ответ от GigaChat")

        return "ИИ временно недоступен. Попробуйте отправить сообщение позже."
