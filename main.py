from flask import Flask

from api.chat import chat_bp
from config.logging_config import setup_logging


# Настраиваем логирование
setup_logging()

app = Flask(__name__)

# Подключаем API
app.register_blueprint(chat_bp)


if __name__ == "__main__":
    app.run(debug=False, port=5000)