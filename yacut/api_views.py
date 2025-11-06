from http import HTTPStatus

from flask import jsonify, request

from . import app, db
from .error_handlers import InvalidAPIUsage
from .models import URLMap


API_ID_NOT_FOUND = 'Указанный id не найден'
API_NO_BODY_ERROR = 'Отсутствует тело запроса'
API_NO_URL_ERROR = '"url" является обязательным полем!'


@app.route('/api/id/', methods=['POST'])
def add_urlmap():
    """API-эндпоинт для создания новой короткой ссылки."""
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage(API_NO_BODY_ERROR)
    if 'url' not in data:
        raise InvalidAPIUsage(API_NO_URL_ERROR)

    short = data.get('custom_id')

    try:
        url_map = URLMap.create(
            original_link=data['url'],
            short=short,
            validate_for_api=True
        )
        db.session.commit()
        return jsonify({
            'url': url_map.original,
            'short_link': url_map.get_short_url()
        }), HTTPStatus.CREATED
    except (ValueError, RuntimeError) as error:
        raise InvalidAPIUsage(str(error))


@app.route('/api/id/<string:short>/', methods=['GET'])
def get_urlmap(short):
    """API-эндпоинт для получения оригинальной ссылки по короткой."""
    url_map = URLMap.get(short)
    if not url_map:
        raise InvalidAPIUsage(API_ID_NOT_FOUND, HTTPStatus.NOT_FOUND)
    return jsonify({'url': url_map.original}), HTTPStatus.OK
