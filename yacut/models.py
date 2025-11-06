import random
import re
from datetime import datetime

from flask import url_for

from . import db
from .settings import (
    ALLOWED_CHARS, GENERATED_SHORT_LENGTH, MAX_GENERATION_ATTEMPTS,
    ORIGINAL_MAX_LENGTH, REDIRECT_VIEW_NAME, REGEX_PATTERN, SHORT_MAX_LENGTH
)


DUPLICATE_SHORT_ERROR = 'Предложенный вариант короткой ссылки уже существует.'
INVALID_SHORT_ERROR = 'Указано недопустимое имя для короткой ссылки'
GENERATION_ERROR = (
    f'Не удалось сгенерировать уникальную короткую ссылку '
    f'за {MAX_GENERATION_ATTEMPTS} попыток.'
)
INVALID_URL_ERROR = 'Недопустимый URL.'


class URLMap(db.Model):
    """Модель для хранения связи между оригинальными и короткими ссылками."""

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(ORIGINAL_MAX_LENGTH), nullable=False)
    short = db.Column(
        db.String(SHORT_MAX_LENGTH), unique=True, index=True, nullable=False
    )
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    @staticmethod
    def get(short):
        """Возвращает объект URLMap по короткому идентификатору."""
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def get_or_404(short):
        """Возвращает объект URLMap или вызывает ошибку 404."""
        return URLMap.query.filter_by(short=short).first_or_404()

    @staticmethod
    def is_short_exists(short):
        """Проверяет, существует ли короткая ссылка в базе."""
        if short == 'files' or URLMap.get(short):
            return True
        return False

    @staticmethod
    def _generate_unique_short():
        """Генерирует уникальную короткую ссылку."""
        for _ in range(MAX_GENERATION_ATTEMPTS):
            short = ''.join(
                random.choices(ALLOWED_CHARS, k=GENERATED_SHORT_LENGTH)
            )
            if not URLMap.is_short_exists(short):
                return short
        raise RuntimeError(GENERATION_ERROR)

    @staticmethod
    def create(original_link, short, commit=True):
        """Создает новую запись в базе, добавляет в сессию."""
        if len(original_link) > ORIGINAL_MAX_LENGTH:
            raise ValueError(INVALID_URL_ERROR)

        # Валидация short
        if short:
            if len(short) > SHORT_MAX_LENGTH or not re.match(REGEX_PATTERN,
                                                             short):
                raise ValueError(INVALID_SHORT_ERROR)
            if URLMap.is_short_exists(short):
                raise ValueError(DUPLICATE_SHORT_ERROR)
        else:
            short = URLMap._generate_unique_short()

        url_map = URLMap(original=original_link, short=short)
        db.session.add(url_map)
        if commit:
            db.session.commit()
        return url_map

    def get_short_url(self):
        """Возвращает абсолютный URL для короткой ссылки."""
        return url_for(
            REDIRECT_VIEW_NAME, short=self.short, _external=True
        )
