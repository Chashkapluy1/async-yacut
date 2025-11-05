from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, Regexp

from .settings import (
    FORM_CUSTOM_ID_LABEL, FORM_CUSTOM_ID_VALIDATION_MSG, FORM_FILES_LABEL,
    FORM_FILES_REQUIRED, FORM_ORIGINAL_LINK_LABEL,
    FORM_ORIGINAL_LINK_REQUIRED, FORM_SUBMIT_BUTTON_CREATE,
    FORM_SUBMIT_BUTTON_UPLOAD, ORIGINAL_MAX_LENGTH, REGEX_PATTERN,
    SHORT_MAX_LENGTH
)


class URLForm(FlaskForm):
    """Форма для создания короткой ссылки."""
    original_link = URLField(
        FORM_ORIGINAL_LINK_LABEL,
        validators=[
            DataRequired(message=FORM_ORIGINAL_LINK_REQUIRED),
            Length(max=ORIGINAL_MAX_LENGTH)
        ]
    )
    custom_id = StringField(
        FORM_CUSTOM_ID_LABEL,
        validators=[
            Length(max=SHORT_MAX_LENGTH),
            Regexp(REGEX_PATTERN, message=FORM_CUSTOM_ID_VALIDATION_MSG),
            Optional()
        ]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_CREATE)


class FileForm(FlaskForm):
    """Форма для загрузки файлов на Яндекс.Диск."""
    files = MultipleFileField(
        FORM_FILES_LABEL,
        validators=[DataRequired(message=FORM_FILES_REQUIRED)]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_UPLOAD)
