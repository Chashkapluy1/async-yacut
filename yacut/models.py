import random
from datetime import datetime

from flask import url_for

from . import db
from .settings import (
    ALLOWED_CHARS, GENERATED_SHORT_LENGTH, MAX_GENERATION_ATTEMPTS,
    ORIGINAL_MAX_LENGTH, REDIRECT_VIEW_NAME, SHORT_MAX_LENGTH
)


class URLMap(db.Model):
    """Модель для хранения связи между оригинальными и короткими ссылками."""

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(ORIGINAL_MAX_LENGTH), nullable=False)
    short = db.Column(
        db.String(SHORT_MAX_LENGTH), unique=True, index=True, nullable=False
    )
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    @staticmethod
    def get(short_id):
        return URLMap.query.filter_by(short=short_id).first()

    @staticmethod
    def get_or_404(short_id):
        return URLMap.query.filter_by(short=short_id).first_or_404()

    @staticmethod
    def is_short_exists(short_id):
        return URLMap.query.filter_by(short=short_id).first() is not None

    @staticmethod
    def _generate_unique_short():
        for _ in range(MAX_GENERATION_ATTEMPTS):
            short_id = ''.join(
                random.choices(ALLOWED_CHARS, k=GENERATED_SHORT_LENGTH)
            )
            if not URLMap.is_short_exists(short_id):
                return short_id
        raise RuntimeError('Could not generate a unique short ID.')

    @staticmethod
    def create(original_link, custom_short=None, add_to_db=True):
        if custom_short:
            if URLMap.is_short_exists(custom_short) or custom_short == 'files':
                raise ValueError(
                    'Предложенный вариант короткой ссылки уже существует.'
                )
            short = custom_short
        else:
            short = URLMap._generate_unique_short()

        url_map = URLMap(original=original_link, short=short)
        if add_to_db:
            db.session.add(url_map)
            db.session.commit()
        return url_map

    def to_dict(self):
        return dict(
            url=self.original,
            short_link=self.get_short_url(),
        )

    def get_short_url(self):
        return url_for(
            REDIRECT_VIEW_NAME, short_id=self.short, _external=True
        )
