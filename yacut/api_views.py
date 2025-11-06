import os
from http import HTTPStatus

from flask import jsonify, request, send_from_directory

from . import app
from .error_handlers import InvalidAPIUsage
from .models import URLMap

API_SHORT_NOT_FOUND = 'Указанный id не найден'
API_NO_BODY_ERROR = 'Отсутствует тело запроса'
API_NO_URL_ERROR = '"url" является обязательным полем!'


@app.route('/api/openapi.yml')
def serve_openapi():
    """Отдает файл спецификации OpenAPI."""
    return send_from_directory(os.path.abspath(os.curdir), 'openapi.yml')


@app.route('/api/id/', methods=['POST'])
def add_url_map():
    """API-эндпоинт для создания новой короткой ссылки."""
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage(API_NO_BODY_ERROR)
    if 'url' not in data:
        raise InvalidAPIUsage(API_NO_URL_ERROR)

    try:
        return jsonify({
            'url': data['url'],
            'short_link': URLMap.create(
                original_link=data['url'],
                short=data.get('custom_id'),
                validate=True
            ).get_short_url()
        }), HTTPStatus.CREATED
    except (ValueError, RuntimeError) as error:
        raise InvalidAPIUsage(str(error))


@app.route('/api/id/<string:short>/', methods=['GET'])
def get_original_url(short):
    """API-эндпоинт для получения оригинальной ссылки по короткой."""
    url_map = URLMap.get(short)
    if not url_map:
        raise InvalidAPIUsage(API_SHORT_NOT_FOUND, HTTPStatus.NOT_FOUND)
    return jsonify({'url': url_map.original}), HTTPStatus.OK
