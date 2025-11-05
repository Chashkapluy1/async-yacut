from flask import flash, redirect, render_template

from . import app, db
from .forms import FileForm, URLForm
from .models import URLMap
from .yandex_disk import async_upload_files_to_disk


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    try:
        url_map = URLMap.create(
            original_link=form.original_link.data,
            custom_short=form.custom_id.data
        )
        return render_template('index.html', form=form, url_map=url_map)
    except (ValueError, RuntimeError) as error:
        flash(str(error))
        return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FileForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    try:
        download_urls = await async_upload_files_to_disk(form.files.data)
        uploaded_files = [
            {
                'filename': filename,
                'url_map': URLMap.create(url, add_to_db=False)
            }
            for filename, url in download_urls.items() if url
        ]
        db.session.bulk_save_objects(
            [file['url_map'] for file in uploaded_files]
        )
        db.session.commit()
        return render_template(
            'files.html', form=form, uploaded_files=uploaded_files
        )
    except Exception as error:
        flash(f'Произошла ошибка при загрузке файлов: {error}')
        return render_template('files.html', form=form)


@app.route('/<string:short_id>')
def redirect_view(short_id):
    url_map = URLMap.get_or_404(short_id)
    return redirect(url_map.original)
