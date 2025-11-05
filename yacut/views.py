from flask import flash, redirect, render_template

from . import app, db
from .forms import FileForm, URLForm
from .models import URLMap
from .yandex_disk import YandexDiskError, async_upload_files_to_disk


@app.route('/', methods=['GET', 'POST'])
def index_view():
    'Обработчик главной страницы.'
    form = URLForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    url_map = URLMap.create(
        original_link=form.original_link.data,
        short=form.custom_id.data
    )
    return render_template(
        'index.html',
        form=form,
        short_url=url_map.get_short_url()
    )


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    'Обработчик страницы загрузки файлов.'
    form = FileForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    try:
        download_urls = await async_upload_files_to_disk(form.files.data)
        processed_files = []
        for filename, url in download_urls.items():
            if url:
                # commit=False, чтобы сделать один коммит в конце
                url_map = URLMap.create(url, commit=False)
                processed_files.append({
                    'filename': filename,
                    'url_map': url_map
                })
        db.session.commit()

        # Расчет URL после коммита, чтобы объекты получили ID
        final_files = [
            {
                'filename': info['filename'],
                'short_url': info['url_map'].get_short_url()
            }
            for info in processed_files
        ]
        return render_template(
            'files.html', form=form, uploaded_files=final_files
        )
    except (YandexDiskError, ValueError, RuntimeError) as error:
        flash(f'Произошла ошибка: {error}')
        db.session.rollback()
        return render_template('files.html', form=form)


@app.route('/<string:short_id>')
def redirect_view(short_id):
    'Перенаправляет пользователя на оригинальный URL.'
    return redirect(URLMap.get_or_404(short_id).original)
