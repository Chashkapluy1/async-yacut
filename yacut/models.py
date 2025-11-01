from datetime import datetime

from . import db


class URLMap(db.Model):
    """Модель для хранения связи между оригинальными и короткими ссылками."""

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.Text, nullable=False)
    short = db.Column(db.String(16), unique=True, index=True, nullable=False)
    timestamp = db.Column(
        db.DateTime, index=True, default=datetime.utcnow
    )
