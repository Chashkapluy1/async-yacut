import asyncio
from http import HTTPStatus

import aiohttp
from flask import current_app


async def upload_one_file(session, file_storage):
    token = current_app.config.get('DISK_TOKEN')
    headers = {'Authorization': f'OAuth {token}'}
    disk_file_path = (
        f"{current_app.config['DISK_APP_PATH']}{file_storage.filename}"
    )

    # Получаем URL для загрузки
    upload_url_endpoint = (
        f"{current_app.config['API_HOST']}{current_app.config['API_VERSION']}"
        "/disk/resources/upload"
    )
    params = {'path': disk_file_path, 'overwrite': 'true'}
    async with session.get(
        upload_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            return file_storage.filename, None
        upload_url = (await response.json())['href']

    # Загружаем файл
    async with session.put(upload_url, data=file_storage.read()) as response:
        if response.status not in [HTTPStatus.CREATED, HTTPStatus.ACCEPTED]:
            return file_storage.filename, None

    # Получаем ссылку для скачивания
    download_url_endpoint = (
        f"{current_app.config['API_HOST']}{current_app.config['API_VERSION']}"
        "/disk/resources/download"
    )
    params = {'path': disk_file_path}
    async with session.get(
        download_url_endpoint, headers=headers, params=params
    ) as response:
        if response.status != HTTPStatus.OK:
            return file_storage.filename, None
        return file_storage.filename, (await response.json()).get('href')


async def async_upload_files_to_disk(files_list):
    if not files_list or (len(files_list) == 1 and not files_list[0].filename):
        return {}
    async with aiohttp.ClientSession() as session:
        tasks = [
            asyncio.ensure_future(upload_one_file(session, file_storage))
            for file_storage in files_list
        ]
        upload_results = await asyncio.gather(*tasks)
        return {
            filename: url for filename, url in upload_results if url
        }
