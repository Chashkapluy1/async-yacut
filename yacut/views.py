import random
import string

from flask import flash, redirect, render_template, url_for
from markupsafe import Markup

from . import app, db
from .forms import FileForm, URLForm
from .models import URLMap
from .yandex_disk import async_upload_files_to_disk

DUPLICATED_ID_MSG = 'Предложенный вариант короткой ссылки уже существует.'


def get_unique_short_id():
    """Генерирует уникальный короткий идентификатор из 6 символов."""
    GENERATION_LENGTH = 6
    ALLOWED_CHARS = string.ascii_letters + string.digits
    while True:
        short_id = ''.join(
            random.choices(ALLOWED_CHARS, k=GENERATION_LENGTH)
        )
        if not URLMap.query.filter_by(short=short_id).first():
            return short_id


@app.route('/', methods=['GET', 'POST'])
def index_view():
    """
    Обрабатывает главную страницу для создания коротких ссылок.
    Поддерживает GET и POST запросы.
    """
    form = URLForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    custom_id = form.custom_id.data

    if custom_id == 'files':
        flash(DUPLICATED_ID_MSG)
        return render_template('index.html', form=form)

    if custom_id:
        if URLMap.query.filter_by(short=custom_id).first():
            flash(DUPLICATED_ID_MSG)
            return render_template('index.html', form=form)
    else:
        custom_id = get_unique_short_id()

    new_link_object = URLMap(
        original=form.original_link.data,
        short=custom_id
    )
    db.session.add(new_link_object)
    db.session.commit()

    link = url_for("redirect_view", short_id=custom_id, _external=True)
    flash_message = Markup(
        'Ваша новая ссылка готова: '
        f'<a href="{link}">{link}</a>'
    )
    flash(flash_message)

    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    """
    Обрабатывает страницу для асинхронной загрузки файлов
    на Яндекс.Диск и создания коротких ссылок.
    Поддерживает GET и POST запросы.
    """
    form = FileForm()
    uploaded_files_info = []
    if form.validate_on_submit():
        files_to_upload = form.files.data
        download_urls_map = await async_upload_files_to_disk(files_to_upload)
        for filename, url in download_urls_map.items():
            if url:
                short_id = get_unique_short_id()
                new_file_link = URLMap(original=url, short=short_id)
                db.session.add(new_file_link)
                uploaded_files_info.append({
                    'filename': filename,
                    'short_link': url_for(
                        'redirect_view', short_id=short_id, _external=True
                    )
                })
        db.session.commit()
    return render_template(
        'files.html', form=form, uploaded_files=uploaded_files_info
    )


@app.route('/<string:short_id>')
def redirect_view(short_id):
    """
    Перенаправляет пользователя по короткой ссылке на оригинальный URL
    или на страницу скачивания файла.
    """
    link_object = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(link_object.original)
