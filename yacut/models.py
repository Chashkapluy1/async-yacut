import random
import string
from datetime import datetime

from flask import url_for

from . import db
from .settings import (
    ALLOWED_CHARS, GENERATED_SHORT_LENGTH, MAX_GENERATION_ATTEMPTS,
    ORIGINAL_MAX_LENGTH, REDIRECT_VIEW_NAME, SHORT_MAX_LENGTH
)

UNIQUE_SHORT_GENERATION_ERROR = 'Не удалось сгенерировать уникальный ID.'
INVALID_SHORT_ERROR = 'Указано недопустимое имя для короткой ссылки.'
DUPLICATE_SHORT_ERROR = 'Предложенный вариант короткой ссылки уже существует.'


class URLMap(db.Model):
    'Модель для хранения связи между оригинальными и короткими ссылками.'
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(ORIGINAL_MAX_LENGTH), nullable=False)
    short = db.Column(
        db.String(SHORT_MAX_LENGTH), unique=True, index=True, nullable=False
    )
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    @staticmethod
    def get(short):
        'Возвращает объект URLMap по короткому идентификатору.'
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def get_or_404(short):
        'Возвращает объект или ошибку 404.'
        return URLMap.query.filter_by(short=short).first_or_404()

    @staticmethod
    def is_short_exists(short):
        'Проверяет существование короткой ссылки в базе.'
        return URLMap.get(short) is not None

    @staticmethod
    def get_unique_short_id():
        'Генерирует уникальную короткую ссылку.'
        for _ in range(MAX_GENERATION_ATTEMPTS):
            short = ''.join(
                random.choices(ALLOWED_CHARS, k=GENERATED_SHORT_LENGTH)
            )
            if not URLMap.is_short_exists(short):
                return short
        raise RuntimeError(UNIQUE_SHORT_GENERATION_ERROR)

    @staticmethod
    def create(original_link, short=None, commit=True):
        'Создает новую запись в базе данных.'
        if not short:
            short = URLMap.get_unique_short_id()

        url_map = URLMap(original=original_link, short=short)
        db.session.add(url_map)
        if commit:
            db.session.commit()
        return url_map

    def get_short_url(self):
        'Возвращает полный URL короткой ссылки.'
        return url_for(
            REDIRECT_VIEW_NAME, short_id=self.short, _external=True
        )
