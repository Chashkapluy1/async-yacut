import os


class Config:
    """Класс конфигурации приложения."""

    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URI', 'sqlite:///db.sqlite3'
    )
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_super_secret_key')
    DISK_TOKEN = os.getenv('DISK_TOKEN')
    JSON_SORT_KEYS = False
