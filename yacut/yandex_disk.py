import asyncio
from http import HTTPStatus

import aiohttp
from flask import current_app


class YandexDiskError(Exception):
    """Кастомное исключение для ошибок при работе с API Яндекс.Диска."""
    pass


async def upload_one_file(session, file_storage, headers):
    """Загружает один файл на Яндекс.Диск."""
    api_base_url = (
        f'{current_app.config["API_HOST"]}'
        f'{current_app.config["API_VERSION"]}/disk/resources'
    )
    upload_url_endpoint = f'{api_base_url}/upload'
    download_url_endpoint = f'{api_base_url}/download'

    disk_file_path = (
        f'{current_app.config["DISK_APP_PATH"]}{file_storage.filename}'
    )

    params = {'path': disk_file_path, 'overwrite': 'true'}
    async with session.get(
        upload_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError('Не удалось получить URL для загрузки.')
        upload_url = (await response.json()).get('href')

    async with session.put(upload_url, data=file_storage.read()) as response:
        if response.status not in [HTTPStatus.CREATED, HTTPStatus.ACCEPTED]:
            raise YandexDiskError('Не удалось загрузить файл.')

    params = {'path': disk_file_path}
    async with session.get(
        download_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            raise YandexDiskError('Не удалось получить ссылку для скачивания.')
        return file_storage.filename, (await response.json()).get('href')


async def async_upload_files_to_disk(files_list):
    """Асинхронно загружает список файлов и возвращает словарь ссылок."""
    if not files_list or (len(files_list) == 1 and not files_list[0].filename):
        raise ValueError('Файлы для загрузки не выбраны.')

    headers = {
        'Authorization': f'OAuth {current_app.config.get("DISK_TOKEN")}'
    }
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(
            *[upload_one_file(session, file, headers) for file in files_list],
            return_exceptions=True
        )

        processed_errors = [r for r in results if isinstance(r, Exception)]
        if processed_errors:
            raise processed_errors[0]

        return {
            filename: url for filename, url in results if url
        }
