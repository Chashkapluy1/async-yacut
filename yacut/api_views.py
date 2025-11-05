import re
from http import HTTPStatus

from flask import jsonify, request

from . import app
from .error_handlers import InvalidAPIUsage
from .models import URLMap
from .settings import (
    API_ID_NOT_FOUND, API_NO_BODY_ERROR, API_NO_URL_ERROR,
    DUPLICATE_SHORT_ERROR, INVALID_SHORT_ERROR, REGEX_PATTERN,
    SHORT_MAX_LENGTH
)


@app.route('/api/id/', methods=['POST'])
def add_urlmap():
    """API-эндпоинт для создания новой короткой ссылки."""
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage(API_NO_BODY_ERROR)
    if 'url' not in data:
        raise InvalidAPIUsage(API_NO_URL_ERROR)

    custom_short = data.get('custom_id')
    if custom_short:
        if (len(custom_short) > SHORT_MAX_LENGTH or
                not re.match(REGEX_PATTERN, custom_short)):
            raise InvalidAPIUsage(INVALID_SHORT_ERROR)
        if URLMap.is_short_exists(custom_short):
            raise InvalidAPIUsage(DUPLICATE_SHORT_ERROR)

    try:
        url_map = URLMap.create(
            original_link=data['url'],
            custom_short=custom_short
        )
        return jsonify(url_map.to_dict()), HTTPStatus.CREATED
    except (ValueError, RuntimeError) as error:
        raise InvalidAPIUsage(str(error))


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_urlmap(short_id):
    """API-эндпоинт для получения оригинальной ссылки по короткой."""
    url_map = URLMap.get(short_id)
    if not url_map:
        raise InvalidAPIUsage(API_ID_NOT_FOUND, HTTPStatus.NOT_FOUND)
    return jsonify({'url': url_map.original}), HTTPStatus.OK
