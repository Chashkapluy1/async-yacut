import asyncio
from http import HTTPStatus

import aiohttp
from flask import current_app

from .settings import API_HOST, API_VERSION, DISK_TOKEN

API_RESOURCES_URL = f'{API_HOST}{API_VERSION}/disk/resources'
UPLOAD_URL_ENDPOINT = f'{API_RESOURCES_URL}/upload'
DOWNLOAD_URL_ENDPOINT = f'{API_RESOURCES_URL}/download'
HEADERS = {'Authorization': f'OAuth {DISK_TOKEN}'}

UPLOAD_URL_ERROR = 'Не удалось получить URL для загрузки.'
UPLOAD_FILE_ERROR = 'Не удалось загрузить файл.'
DOWNLOAD_URL_ERROR = 'Не удалось получить ссылку для скачивания.'
NO_FILES_ERROR = 'Файлы для загрузки не выбраны.'


class YandexDiskError(Exception):
    """Кастомное исключение для ошибок при работе с API Яндекс.Диска."""
    pass


async def upload_one_file(session, file_storage):
    """Загружает один файл на Яндекс.Диск и возвращает только URL."""
    disk_file_path = (
        f'{current_app.config["DISK_APP_PATH"]}{file_storage.filename}'
    )

    async with session.get(
        UPLOAD_URL_ENDPOINT,
        headers=HEADERS,
        params={'path': disk_file_path, 'overwrite': 'true'}
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError(UPLOAD_URL_ERROR)
        upload_url = (await response.json()).get('href')

    async with session.put(upload_url, data=file_storage.read()) as response:
        if response.status not in [HTTPStatus.CREATED, HTTPStatus.ACCEPTED]:
            raise YandexDiskError(UPLOAD_FILE_ERROR)

    async with session.get(
        DOWNLOAD_URL_ENDPOINT,
        headers=HEADERS,
        params={'path': disk_file_path}
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError(DOWNLOAD_URL_ERROR)
        return (await response.json()).get('href')


async def async_upload_files_to_disk(files_list):
    """Асинхронно загружает список файлов и возвращает список ссылок."""
    async with aiohttp.ClientSession() as session:
        return await asyncio.gather(
            *[upload_one_file(session, file) for file in files_list]
        )
