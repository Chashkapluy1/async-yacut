import random
import re
from datetime import datetime

from flask import url_for

from . import db
from .settings import (
    ALLOWED_CHARS, FORBIDDEN_SHORT_VALUES, GENERATED_SHORT_LENGTH,
    MAX_GENERATION_ATTEMPTS, ORIGINAL_MAX_LENGTH, REDIRECT_VIEW_NAME,
    REGEX_PATTERN, SHORT_MAX_LENGTH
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
    def get(short, raise_404=False):
        """
        Возвращает объект URLMap по короткому идентификатору.
        Если raise_404=True, выбрасывает ошибку 404, если объект не найден.
        """
        query = URLMap.query.filter_by(short=short)
        return query.first_or_404() if raise_404 else query.first()

    @staticmethod
    def is_short_exists(short):
        """Проверяет, является ли имя запрещенным или уже существует в базе."""
        return short in FORBIDDEN_SHORT_VALUES or bool(URLMap.get(short))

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
    def create(original_link, short=None, commit=True, validate=False):
        """Создает новую запись в базе."""
        if validate:
            if len(original_link) > ORIGINAL_MAX_LENGTH:
                raise ValueError(INVALID_URL_ERROR)
            if short:
                if len(short) > SHORT_MAX_LENGTH or not re.match(REGEX_PATTERN,
                                                                 short):
                    raise ValueError(INVALID_SHORT_ERROR)

        if short:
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
