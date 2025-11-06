import asyncio
from http import HTTPStatus

import aiohttp
from flask import current_app

# Константы-ШАБЛОНЫ, которые не зависят от приложения.
API_RESOURCES_URL = '{host}{version}/disk/resources'
UPLOAD_URL_ENDPOINT = '{base_url}/upload'
DOWNLOAD_URL_ENDPOINT = '{base_url}/download'
AUTH_HEADER = 'OAuth {token}'

# Константы для сообщений об ошибках.
UPLOAD_URL_ERROR = 'Не удалось получить URL для загрузки.'
UPLOAD_FILE_ERROR = 'Не удалось загрузить файл.'
DOWNLOAD_URL_ERROR = 'Не удалось получить ссылку для скачивания.'
NO_FILES_ERROR = 'Файлы для загрузки не выбраны.'


class YandexDiskError(Exception):
    """Кастомное исключение для ошибок при работе с API Яндекс.Диска."""
    pass


async def upload_one_file(session, file_storage, headers):
    """Загружает один файл на Яндекс.Диск."""
    api_base_url = API_RESOURCES_URL.format(
        host=current_app.config['API_HOST'],
        version=current_app.config['API_VERSION']
    )
    upload_url_endpoint = UPLOAD_URL_ENDPOINT.format(base_url=api_base_url)
    download_url_endpoint = DOWNLOAD_URL_ENDPOINT.format(base_url=api_base_url)

    disk_file_path = (
        f'{current_app.config["DISK_APP_PATH"]}{file_storage.filename}'
    )

    async with session.get(
        upload_url_endpoint,
        headers=headers,
        params={'path': disk_file_path, 'overwrite': 'true'}
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError(UPLOAD_URL_ERROR)
        upload_url = (await response.json()).get('href')

    async with session.put(upload_url, data=file_storage.read()) as response:
        if response.status not in [HTTPStatus.CREATED, HTTPStatus.ACCEPTED]:
            raise YandexDiskError(UPLOAD_FILE_ERROR)

    async with session.get(
        download_url_endpoint,
        headers=headers,
        params={'path': disk_file_path}
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError(DOWNLOAD_URL_ERROR)
        return (await response.json()).get('href')


async def async_upload_files_to_disk(files_list):
    """Асинхронно загружает список файлов и возвращает список ссылок."""
    headers = {
        'Authorization': AUTH_HEADER.format(
            token=current_app.config.get('DISK_TOKEN')
        )
    }
    async with aiohttp.ClientSession() as session:
        return await asyncio.gather(
            *[upload_one_file(session, file, headers) for file in files_list]
        )
