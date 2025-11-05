import os
import string


# Базовая конфигурация Flask
class Config:
    'Класс конфигурации Flask-приложения.'
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///db.sqlite3')
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_super_secret_key')
    JSON_SORT_KEYS = False

    # Константы для Яндекс.Диска
    DISK_TOKEN = os.getenv('DISK_TOKEN')
    API_HOST = 'https://cloud-api.yandex.net/'
    API_VERSION = 'v1'
    DISK_APP_PATH = 'app:/'


# Константы, определяющие логику
ORIGINAL_MAX_LENGTH = 2048
SHORT_MAX_LENGTH = 16
GENERATED_SHORT_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 100
ALLOWED_CHARS = string.ascii_letters + string.digits
REGEX_PATTERN = f'^[{ALLOWED_CHARS}]*$'

# Имя эндпоинта для редиректа
REDIRECT_VIEW_NAME = 'redirect_view'
