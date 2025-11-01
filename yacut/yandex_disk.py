import asyncio

import aiohttp
from flask import current_app


API_HOST = 'https://cloud-api.yandex.net/'
API_VERSION = 'v1'
DISK_APP_PATH = 'app:/'


async def upload_one_file(session, file_storage):
    token = current_app.config.get('DISK_TOKEN')
    if not token:
        print("Ошибка: Токен Яндекс.Диска не найден в конфигурации!")
        return file_storage.filename, None

    auth_headers = {'Authorization': f'OAuth {token}'}
    filename = file_storage.filename
    disk_file_path = f'{DISK_APP_PATH}{filename}'

    try:
        # URL для загрузки
        upload_url_endpoint = f'{API_HOST}{API_VERSION}/disk/resources/upload'
        upload_params = {'path': disk_file_path, 'overwrite': 'true'}
        async with session.get(
            upload_url_endpoint, headers=auth_headers, params=upload_params
        ) as response:
            if response.status != 200:
                return filename, None
            response_data = await response.json()
            upload_url = response_data['href']

        # Загрузка файла
        async with session.put(
            upload_url, data=file_storage.read()
        ) as response:
            if response.status not in [201, 202]:
                return filename, None

        # Опубликовать файл
        publish_url_endpoint = (
            f'{API_HOST}{API_VERSION}'
            '/disk/resources/publish'
        )
        publish_params = {'path': disk_file_path}
        async with session.put(
            publish_url_endpoint, headers=auth_headers, params=publish_params
        ) as response:
            if response.status != 200:
                return filename, None

        # Получить публичную ссылку
        meta_url_endpoint = f'{API_HOST}{API_VERSION}/disk/resources'
        meta_params = {'path': disk_file_path, 'fields': 'public_url'}
        async with session.get(
            meta_url_endpoint, headers=auth_headers, params=meta_params
        ) as response:
            if response.status != 200:
                return filename, None
            meta_data = await response.json()
            return filename, meta_data.get('public_url')

    except Exception as error:
        print(f"Ошибка при обработке файла {filename}: {error}")
        return filename, None


async def async_upload_files_to_disk(files_list):
    if not files_list or (len(files_list) == 1 and not files_list[0].filename):
        return {}
    tasks = []
    async with aiohttp.ClientSession() as session:
        for file_storage in files_list:
            task = asyncio.ensure_future(upload_one_file(session,
                                                         file_storage))
            tasks.append(task)
        upload_results = await asyncio.gather(*tasks)
        return {
            filename: url for filename, url in upload_results if url
        }
