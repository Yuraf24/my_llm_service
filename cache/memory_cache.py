import time
import logging
from config.settings import Config

# Хранилище кеша
cache = {}


def get_cache(key):
    """
    Получает данные из кеша.
    """

    item = cache.get(key)

    if item is None:
        logging.info("CACHE MISS")
        return None

    if time.time() > item["expires_at"]:
        del cache[key]
        logging.info("CACHE MISS")
        return None

    logging.info("CACHE HIT")
    return item["value"]


def set_cache(key, value):
    """
    Сохраняет данные в кеше.
    """

    cache[key] = {
        "value": value,
        "expires_at": time.time() + Config.CACHE_TTL
    }
