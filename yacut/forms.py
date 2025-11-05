from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField, ValidationError
from wtforms.validators import DataRequired, Length, Optional, Regexp

from .models import URLMap
from .settings import (
    FORM_FILES_LABEL, FORM_FILES_REQUIRED, FORM_ORIGINAL_LINK_LABEL,
    FORM_ORIGINAL_LINK_REQUIRED, FORM_SHORT_LINK_LABEL,
    FORM_SHORT_LINK_VALIDATION_MSG, FORM_SUBMIT_BUTTON_CREATE,
    FORM_SUBMIT_BUTTON_UPLOAD, ORIGINAL_MAX_LENGTH, REGEX_PATTERN,
    SHORT_MAX_LENGTH
)

DUPLICATE_SHORT_ERROR = 'Предложенный вариант короткой ссылки уже существует.'


class URLForm(FlaskForm):
    'Форма для создания короткой ссылки.'
    original_link = URLField(
        FORM_ORIGINAL_LINK_LABEL,
        validators=[
            DataRequired(message=FORM_ORIGINAL_LINK_REQUIRED),
            Length(max=ORIGINAL_MAX_LENGTH)
        ]
    )
    custom_id = StringField(
        FORM_SHORT_LINK_LABEL,
        validators=[
            Length(max=SHORT_MAX_LENGTH),
            Regexp(REGEX_PATTERN, message=FORM_SHORT_LINK_VALIDATION_MSG),
            Optional()
        ]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_CREATE)

    def validate_custom_id(self, field):
        'Проверяет, что короткая ссылка не занята и не равна "files".'
        if field.data:
            if field.data == 'files' or URLMap.is_short_exists(field.data):
                raise ValidationError(DUPLICATE_SHORT_ERROR)


class FileForm(FlaskForm):
    'Форма для загрузки файлов на Яндекс.Диск.'
    files = MultipleFileField(
        FORM_FILES_LABEL,
        validators=[DataRequired(message=FORM_FILES_REQUIRED)]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_UPLOAD)
