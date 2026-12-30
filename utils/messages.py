# utils/messages.py
"""
Централизованная система сообщений бота.
Все тексты хранятся в data/bot_messages.json
"""
import json
import os
import random

_MESSAGES = {}


def _messages_path() -> str:
    """Путь к data/bot_messages.json от корня проекта"""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "data", "bot_messages.json")


def load_messages() -> None:
    """Загружает все сообщения из JSON"""
    global _MESSAGES
    path = _messages_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            _MESSAGES = json.load(f)
        print(f"✅ bot_messages.json загружен: {path}")
    except FileNotFoundError:
        print(f"❌ bot_messages.json не найден: {path}")
        _MESSAGES = {}
    except Exception as e:
        print(f"❌ Ошибка загрузки bot_messages.json: {e}")
        _MESSAGES = {}


def get_message(section: str, key: str, default: str = "", **kwargs) -> str:
    """Получает сообщение с поддержкой вариативности (списки) и шаблонов"""
    if not _MESSAGES:
        return default

    data = _MESSAGES.get(section, {}).get(key, default)

    # Поддержка списка вариантов — выбираем случайный
    if isinstance(data, list) and data:
        text = random.choice(data)
    else:
        text = data

    # Применяем шаблон (error/success и т.д.)
    template_key = "error" if section == "errors" else section
    template = _MESSAGES.get("templates", {}).get(template_key)
    if template and text:
        try:
            text = template.format(text=text)
        except Exception:
            pass

    # Подставляем переменные ({member}, {id} и т.д.)
    if text and kwargs:
        try:
            text = text.format(**kwargs)
        except Exception:
            pass

    return text or default


def get_funny_response() -> str:
    """Реакция на неизвестную команду"""
    responses = _MESSAGES.get("funny_responses")
    if not responses:
        responses = ["Хуйню какую-то пишешь, братан 😂"]
    return random.choice(responses)
