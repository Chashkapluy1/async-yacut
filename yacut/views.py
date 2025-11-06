from flask import flash, redirect, render_template

from . import app, db
from .forms import FileForm, URLForm
from .models import URLMap
from .yandex_disk import YandexDiskError, async_upload_files_to_disk

YANDEX_DISK_ERROR_MESSAGE = (
    'Ошибка при загрузке файлов на Яндекс.Диск: {error}'
)
DB_ERROR_MESSAGE = 'Ошибка при работе с базой данных: {error}'


@app.route('/', methods=['GET', 'POST'])
def index_view():
    """Обработчик главной страницы."""
    form = URLForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    try:
        url_map = URLMap.create(
            original_link=form.original_link.data,
            short=form.custom_id.data
        )
        db.session.commit()
        return render_template(
            'index.html',
            form=form,
            short_url=url_map.get_short_url()
        )
    except (ValueError, RuntimeError) as error:
        flash(str(error))
        return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    """Обработчик страницы для загрузки файлов."""
    form = FileForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    try:
        download_urls = await async_upload_files_to_disk(form.files.data)
    except (YandexDiskError, ValueError) as error:
        flash(YANDEX_DISK_ERROR_MESSAGE.format(error=error))
        return render_template('files.html', form=form)

    try:
        processed_files = []
        for filename, url in download_urls.items():
            if url:
                url_map = URLMap.create(url, short=None)
                processed_files.append({
                    'filename': filename,
                    'url_map': url_map
                })
        db.session.commit()

        final_files_list = [
            {
                'filename': info['filename'],
                'short_url': info['url_map'].get_short_url()
            }
            for info in processed_files
        ]
        return render_template(
            'files.html', form=form, uploaded_files=final_files_list
        )
    except RuntimeError as error:
        flash(DB_ERROR_MESSAGE.format(error=error))
        db.session.rollback()
        return render_template('files.html', form=form)


@app.route('/<string:short>')
def redirect_view(short):
    """Перенаправляет пользователя на оригинальный URL."""
    return redirect(URLMap.get_or_404(short).original)
