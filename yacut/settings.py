import os
import string


# Базовая конфигурация Flask
class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URI", "sqlite:///db.sqlite3")
    SECRET_KEY = os.getenv("SECRET_KEY", "default_super_secret_key")
    JSON_SORT_KEYS = False

    # Константы для Яндекс.Диска
    DISK_TOKEN = os.getenv("DISK_TOKEN")
    API_HOST = "https://cloud-api.yandex.net/"
    API_VERSION = "v1"
    DISK_APP_PATH = "app:/"


# Константы для модели и форм
ORIGINAL_MAX_LENGTH = 2048
SHORT_MAX_LENGTH = 16
GENERATED_SHORT_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 10
ALLOWED_CHARS = string.ascii_letters + string.digits
REGEX_PATTERN = f"^[{ALLOWED_CHARS}]*$"

# Константы для имен эндпоинтов
REDIRECT_VIEW_NAME = "redirect_view"

# Константы для сообщений
DUPLICATE_SHORT_ERROR = "Предложенный вариант короткой ссылки уже существует."
INVALID_SHORT_ERROR = "Указано недопустимое имя для короткой ссылки"
API_NO_BODY_ERROR = "Отсутствует тело запроса"
API_NO_URL_ERROR = '"url" является обязательным полем!'
API_ID_NOT_FOUND = "Указанный id не найден"
FORM_ORIGINAL_LINK_LABEL = "Длинная ссылка"
FORM_ORIGINAL_LINK_REQUIRED = "Обязательное поле"
FORM_CUSTOM_ID_LABEL = "Ваш вариант короткой ссылки (необязательно)"
FORM_CUSTOM_ID_VALIDATION_MSG = "Используйте только латинские буквы и цифры"
FORM_SUBMIT_BUTTON_CREATE = "Создать"
FORM_FILES_LABEL = "Выберите файлы"
FORM_FILES_REQUIRED = "Выберите хотя бы один файл"
FORM_SUBMIT_BUTTON_UPLOAD = "Загрузить"
