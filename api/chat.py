from services.logic import process_message
from flask import Blueprint, request, jsonify

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/chat", methods=["POST"])
def chat():
    # Получаем JSON из запроса
    data = request.get_json(silent=True)

    # Проверяем наличие JSON
    if not isinstance(data, dict):
        return jsonify({
            "error": "Ожидается JSON-запрос"
        }), 400

    # Проверяем наличие поля message
    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "error": "Поле message обязательно и не должно быть пустым"
        }), 400

    # Проверяем длину сообщения
    if len(message) > 1000:
        return jsonify({
            "error": "Сообщение не должно превышать 1000 символов"
        }), 400

    # Передаём сообщение в бизнес-логику
    response = process_message(message)

    return jsonify({
        "status": "success",
        "message": message,
        "response": response
    }), 200
