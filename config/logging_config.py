import logging
import json


class JsonFormatter(logging.Formatter):
    """
    Форматирует логи в JSON.
    """

    def format(self, record):
        log_data = {
            "level": record.levelname,
            "message": record.getMessage(),
            "service": "my_llm_service"
        }

        return json.dumps(log_data, ensure_ascii=False)


def setup_logging():
    """
    Настраивает JSON-логирование.
    """

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.addHandler(handler)
