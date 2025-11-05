from http import HTTPStatus

from flask import jsonify, request

from . import app, db
from .error_handlers import InvalidAPIUsage
from .models import (
    DUPLICATE_SHORT_ERROR, INVALID_SHORT_ERROR, SHORT_MAX_LENGTH, URLMap
)

API_NO_BODY_ERROR = 'Отсутствует тело запроса'
API_NO_URL_ERROR = '"url" является обязательным полем!'
API_ID_NOT_FOUND = 'Указанный id не найден'


@app.route('/api/id/', methods=['POST'])
def add_url():
    'API-эндпоинт для создания новой короткой ссылки.'
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage(API_NO_BODY_ERROR)
    if 'url' not in data:
        raise InvalidAPIUsage(API_NO_URL_ERROR)

    short_id = data.get('custom_id')
    if short_id:
        if len(short_id) > SHORT_MAX_LENGTH or not short_id.isalnum():
            raise InvalidAPIUsage(INVALID_SHORT_ERROR)
        if URLMap.is_short_exists(short_id):
            raise InvalidAPIUsage(DUPLICATE_SHORT_ERROR)

    url_map = URLMap.create(
        original_link=data['url'],
        short=short_id
    )
    return jsonify({
        'url': url_map.original,
        'short_link': url_map.get_short_url()
    }), HTTPStatus.CREATED


@app.route('/api/id/<string:short>/', methods=['GET'])
def get_url(short):
    'API-эндпоинт для получения оригинальной ссылки по короткой.'
    url_map = URLMap.get(short)
    if not url_map:
        raise InvalidAPIUsage(API_ID_NOT_FOUND, HTTPStatus.NOT_FOUND)
    return jsonify({'url': url_map.original}), HTTPStatus.OK```

### `yacut/yandex_disk.py`

```python
import asyncio
from http import HTTPStatus

import aiohttp
from flask import current_app


class YandexDiskError(Exception):
    'Кастомное исключение для ошибок при работе с Яндекс.Диском.'
    pass


async def _get_api_endpoints():
    'Возвращает эндпоинты API Яндекс.Диска.'
    api_host = current_app.config['API_HOST']
    api_version = current_app.config['API_VERSION']
    base_url = f'{api_host}{api_version}/disk/resources'
    return f'{base_url}/upload', f'{base_url}/download'


async def upload_one_file(session, file_storage, headers):
    'Загружает один файл на Яндекс.Диск.'
    upload_url_endpoint, download_url_endpoint = await _get_api_endpoints()
    disk_file_path = (
        f"{current_app.config['DISK_APP_PATH']}{file_storage.filename}"
    )

    # 1. Получаем URL для загрузки
    params = {'path': disk_file_path, 'overwrite': 'true'}
    async with session.get(
        upload_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError('Не удалось получить URL для загрузки.')
        upload_url = (await response.json()).get('href')

    # 2. Загружаем файл
    async with session.put(upload_url, data=file_storage.read()) as response:
        if response.status not in [HTTPStatus.CREATED, HTTPStatus.ACCEPTED]:
            raise YandexDiskError('Не удалось загрузить файл.')

    # 3. Получаем ссылку для скачивания
    params = {'path': disk_file_path}
    async with session.get(
        download_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError('Не удалось получить ссылку для скачивания.')
        return file_storage.filename, (await response.json()).get('href')


async def async_upload_files_to_disk(files_list):
    'Асинхронно загружает список файлов и возвращает словарь ссылок.'
    if not files_list or (len(files_list) == 1 and not files_list[0].filename):
        raise ValueError('Файлы для загрузки не выбраны.')

    headers = {
        'Authorization': f'OAuth {current_app.config.get("DISK_TOKEN")}'
    }
    async with aiohttp.ClientSession() as session:
        tasks = [
            upload_one_file(session, file, headers) for file in files_list
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Проверяем, были ли исключения во время выполнения
        errors = [res for res in results if isinstance(res, Exception)]
        if errors:
            raise errors[0]

        return {
            filename: url for filename, url in results if url
        }
