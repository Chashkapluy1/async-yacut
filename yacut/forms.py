from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField, ValidationError
from wtforms.validators import DataRequired, Length, Optional, Regexp

from .models import URLMap
from .settings import (
    ORIGINAL_MAX_LENGTH, REGEX_PATTERN, SHORT_MAX_LENGTH
)


FORM_ORIGINAL_LINK_LABEL = 'Длинная ссылка'
FORM_ORIGINAL_LINK_REQUIRED = 'Обязательное поле'
FORM_SHORT_LABEL = 'Ваш вариант короткой ссылки (необязательно)'
FORM_SHORT_VALIDATION_MSG = 'Используйте только латинские буквы и цифры'
FORM_SUBMIT_BUTTON_CREATE = 'Создать'
DUPLICATE_OR_RESERVED_ERROR = (
    'Предложенный вариант короткой ссылки уже существует.'
)

FORM_FILES_LABEL = 'Выберите файлы'
FORM_FILES_REQUIRED = 'Выберите хотя бы один файл'
FORM_SUBMIT_BUTTON_UPLOAD = 'Загрузить'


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
        FORM_SHORT_LABEL,
        validators=[
            Length(max=SHORT_MAX_LENGTH),
            Regexp(REGEX_PATTERN, message=FORM_SHORT_VALIDATION_MSG),
            Optional()
        ]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_CREATE)

    def validate_custom_id(self, field):
        """
        Проверяет, что предложенное имя:
        1. Не является зарезервированным словом ('files').
        2. Еще не занято в базе данных.
        """
        if field.data:
            if field.data == 'files' or URLMap.is_short_exists(field.data):
                raise ValidationError(DUPLICATE_OR_RESERVED_ERROR)


class FileForm(FlaskForm):
    """Форма для загрузки файлов на Яндекс.Диск."""
    files = MultipleFileField(
        FORM_FILES_LABEL,
        validators=[DataRequired(message=FORM_FILES_REQUIRED)]
    )
    submit = SubmitField(FORM_SUBMIT_BUTTON_UPLOAD)
