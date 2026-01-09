"""
Конфигурация приложения
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API ключи для погодных сервисов
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
WEATHERAPI_KEY = os.getenv('WEATHERAPI_KEY', '')

# Настройки базы данных для истории запросов
# Используем SQLite для простоты, в продакшене можно использовать PostgreSQL
DATABASE_PATH = os.getenv('DATABASE_PATH', 'weather_history.db')

# Настройки Flask
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# Настройки multiprocessing
MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))

