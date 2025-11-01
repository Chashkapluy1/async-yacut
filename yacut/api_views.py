import re

from flask import jsonify, request, url_for

from . import app, db
from .error_handlers import InvalidAPIUsage
from .models import URLMap
from .views import get_unique_short_id


@app.route('/api/id/', methods=['POST'])
def create_short_id():
    """Создает новую короткую ссылку."""
    request_data = request.get_json(silent=True)
    if not request_data:
        raise InvalidAPIUsage('Отсутствует тело запроса')
    if 'url' not in request_data:
        raise InvalidAPIUsage('"url" является обязательным полем!')

    custom_id = request_data.get('custom_id')
    if custom_id:
        if (len(custom_id) > 16 or
                not re.match(r'^[A-Za-z0-9_]+$', custom_id)):
            raise InvalidAPIUsage(
                'Указано недопустимое имя для короткой ссылки'
            )
        if URLMap.query.filter_by(short=custom_id).first():
            raise InvalidAPIUsage(
                'Предложенный вариант короткой ссылки уже существует.'
            )
    else:
        custom_id = get_unique_short_id()

    new_link_object = URLMap(original=request_data['url'], short=custom_id)
    db.session.add(new_link_object)
    db.session.commit()
    response_body = {
        'url': new_link_object.original,
        'short_link': url_for(
            'redirect_view', short_id=new_link_object.short, _external=True
        )
    }
    return jsonify(response_body), 201


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_url(short_id):
    """Возвращает оригинальную ссылку по короткому идентификатору."""
    link_object = URLMap.query.filter_by(short=short_id).first()
    if not link_object:
        raise InvalidAPIUsage('Указанный id не найден', 404)
    return jsonify({'url': link_object.original}), 200
