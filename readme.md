# YaCut: Сервис укорачивания ссылок

![YaCut CI/CD](https://github.com/Chashkapluy1/async-yacut/actions/workflows/main.yml/badge.svg)

## Описание проекта

**YaCut** — это сервис для создания коротких ссылок. Пользователи могут превратить длинные URL-адреса в короткие для удобства обмена. Сервис также предоставляет API для интеграции с другими приложениями.

Дополнительная функция — асинхронная загрузка файлов на Яндекс Диск с генерацией уникальных коротких ссылок для их скачивания.

## Технологический стек

- Python 3
- Flask
- SQLAlchemy
- aiohttp (для асинхронных запросов)
- pytest, pytest-asyncio
- Yandex Disk API
- СУБД: SQLite

## Как запустить проект

1.  **Клонируйте репозиторий:**
    ```bash
    git clone git@github.com:Chashkapluy1/async-yacut.git
    cd async-yacut
    ```

2.  **Создайте и активируйте виртуальное окружение:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # Для Windows: venv\Scripts\activate
    ```

3.  **Установите зависимости:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Настройте переменные окружения:**
    Создайте в корне проекта файл `.env` и добавьте в него следующие переменные:

    ```.env
    FLASK_APP=yacut
    SECRET_KEY=ВАШ_СЕКРЕТНЫЙ_КЛЮЧ
    DATABASE_URI=sqlite:///db.sqlite3
    DISK_TOKEN=ВАШ_ТОКЕН_ЯНДЕКС_ДИСКА
    ```
    *   `SECRET_KEY` - любая случайная строка.
    *   `DISK_TOKEN` - токен, полученный по [инструкции Яндекса](https://yandex.ru/dev/disk/poligon/).

5.  **Примените миграции базы данных:**
    ```bash
    flask db upgrade
    ```

6.  **Запустите приложение:**
    ```bash
    flask run
    ```
    Сервис будет доступен по адресу [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Документация API

Спецификация API (файл `openapi.yml`) доступна по адресу [http://127.0.0.1:5000/api/openapi.yml](http://127.0.0.1:5000/api/openapi.yml) после запуска приложения.

## API Эндпоинты

### Создание короткой ссылки

- **URL:** `/api/id/`
- **Метод:** `POST`
- **Тело запроса (JSON):**
  ```json
  {
    "url": "https://practicum.yandex.ru/",
    "custom_id": "yandex"
  }
  ```
- **Успешный ответ (201 Created):**
  ```json
  {
    "url": "https://practicum.yandex.ru/",
    "short_link": "http://localhost/yandex"
  }
  ```

### Получение оригинальной ссылки

- **URL:** `/api/id/<short>/`
- **Метод:** `GET`
- **Пример запроса:** `GET /api/id/yandex/`
- **Успешный ответ (200 OK):**
  ```json
  {
    "url": "https://practicum.yandex.ru/"
  }
  ```

## Автор

**Имя:** Павел Лагерев
*   **GitHub:** [Chashkapluy1](https://github.com/Chashkapluy1)
*   **Telegram:** [@Chashkapluy](https://t.me/Chashkapluy)