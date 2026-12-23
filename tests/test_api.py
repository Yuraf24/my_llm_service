import api.chat as chat_module
import pytest

def test_valid_message(monkeypatch):
    """Проверяет правильный запрос."""

    monkeypatch.setattr(
        chat_module,
        "process_message",
        lambda message: "Тестовый ответ"
    )

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={"message": "Привет"}
    )

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert response.json["response"] == "Тестовый ответ"


def test_empty_message():
    """Проверяет пустое сообщение."""

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={"message": ""}
    )

    assert response.status_code == 400


def test_long_message():
    """Проверяет сообщение длиннее 1000 символов."""

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={"message": "А" * 1001}
    )

    assert response.status_code == 400


def test_fallback(monkeypatch):
    """Проверяет fallback при ошибке GigaChat."""

    import services.logic as logic_module
    from llm.client import LLMUnavailableError
    from cache.memory_cache import cache

    def fake_llm_response(prompt):
        raise LLMUnavailableError("GigaChat недоступен")

    monkeypatch.setattr(
        logic_module,
        "get_llm_response",
        fake_llm_response
    )

    cache.clear()

    response = logic_module.process_message("Тест ошибки")

    assert response == (
        "ИИ временно недоступен. Попробуйте отправить сообщение позже."
    )

    cache.clear()


def test_cache_hit(monkeypatch):
    """Проверяет повторное использование кеша."""

    import services.logic as logic_module
    from cache.memory_cache import cache

    cache.clear()

    calls = {"count": 0}

    def fake_llm_response(prompt):
        calls["count"] += 1
        return "Тестовый ответ"

    monkeypatch.setattr(
        logic_module,
        "get_llm_response",
        fake_llm_response
    )

    response1 = logic_module.process_message("Что такое Docker?")
    response2 = logic_module.process_message("Что такое Docker?")

    assert response1 == response2
    assert calls["count"] == 1

    cache.clear()


def test_cache_key_changes_with_system_prompt():
    """Проверяет изменение ключа при смене системного промпта."""

    from services.logic import create_cache_key

    prompt1 = {
        "system": "Ты полезный ассистент",
        "user": "Что такое Docker?"
    }

    prompt2 = {
        "system": "Ты технический эксперт",
        "user": "Что такое Docker?"
    }

    assert create_cache_key(prompt1) != create_cache_key(prompt2)


def test_cache_key_changes_with_model(monkeypatch):
    """Проверяет изменение ключа при смене модели."""

    from services.logic import create_cache_key
    import services.logic as logic_module

    prompt = {
        "system": "Ты полезный ассистент",
        "user": "Что такое Docker?"
    }

    monkeypatch.setattr(
        logic_module,
        "get_model_settings",
        lambda: {
            "model": "GigaChat-2",
            "scope": "GIGACHAT_API_PERS"
        }
    )

    key1 = create_cache_key(prompt)

    monkeypatch.setattr(
        logic_module,
        "get_model_settings",
        lambda: {
            "model": "GigaChat-3-Pro",
            "scope": "GIGACHAT_API_PERS"
        }
    )

    key2 = create_cache_key(prompt)

    assert key1 != key2


def test_cache_expiration(monkeypatch):
    """Проверяет удаление просроченного кеша."""

    import cache.memory_cache as cache_module

    current_time = {"value": 1000}

    monkeypatch.setattr(
        cache_module.time,
        "time",
        lambda: current_time["value"]
    )

    cache_module.cache.clear()

    cache_module.set_cache("test", "Ответ")

    assert cache_module.get_cache("test") == "Ответ"

    current_time["value"] += 601

    assert cache_module.get_cache("test") is None

    cache_module.cache.clear()


def test_invalid_json():
    """Проверяет запрос без JSON."""

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        data="не JSON",
        content_type="text/plain"
    )

    assert response.status_code == 400


def test_missing_message():
    """Проверяет отсутствие поля message."""

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={}
    )

    assert response.status_code == 400


def test_message_is_not_string():
    """Проверяет передачу числа вместо строки."""

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={"message": 123}
    )

    assert response.status_code == 400


def test_maximum_allowed_message(monkeypatch):
    """Проверяет сообщение длиной ровно 1000 символов."""

    monkeypatch.setattr(
        chat_module,
        "process_message",
        lambda message: "Тестовый ответ"
    )

    from main import app

    client = app.test_client()

    response = client.post(
        "/chat",
        json={"message": "А" * 1000}
    )

    assert response.status_code == 200

def test_empty_gigachat_response(monkeypatch):
    """Проверяет обработку пустого ответа GigaChat."""

    from types import SimpleNamespace
    import llm.client as client_module
    from llm.client import get_llm_response, LLMUnavailableError

    class FakeGigaChat:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def chat(self, payload):
            return SimpleNamespace(choices=[])

    monkeypatch.setattr(
        client_module,
        "GigaChat",
        FakeGigaChat
    )

    monkeypatch.setattr(
        client_module.Config,
        "GIGACHAT_CREDENTIALS",
        "test_credentials"
    )

    prompt = {
        "system": "Тест",
        "user": "Привет"
    }

    with pytest.raises(LLMUnavailableError):
        get_llm_response(prompt)