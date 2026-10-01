"""
Модуль для валидации данных CSV.

Валидация — грубый фильтр в точках создания стопки:
жёсткие отказы только для пустого, не-текстового содержимого и
контрольных символов; остальное — предупреждения.
"""
import csv
import io
import re
from typing import List
from dataclasses import dataclass

from localization import _
from utils.file_utils import detect_delimiter_from_content, detect_encoding_from_bytes
from logger_builder.logger_builder import get_logger

logger = get_logger("validation")

_CONTROL_CHARS_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
_MAX_ROWS_IN_WARNING = 10


@dataclass
class ValidationResult:
    """
    Результат валидации CSV файла.
    """
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    row_count: int = 0
    column_count: int = 0
    encoding: str = ""
    delimiter: str = ""

    def add_error(self, error: str) -> None:
        """Добавляет ошибку валидации."""
        self.errors.append(error)
        self.is_valid = False

    def add_warning(self, warning: str) -> None:
        """Добавляет предупреждение валидации."""
        self.warnings.append(warning)


def _format_row_numbers(rows: List[int]) -> str:
    """
    Форматирует номера строк для предупреждения: первые 10 номеров,
    при большем количестве — с суффиксом '+N'.
    """
    text = ", ".join(str(row) for row in rows[:_MAX_ROWS_IN_WARNING])
    if len(rows) > _MAX_ROWS_IN_WARNING:
        text += f" +{len(rows) - _MAX_ROWS_IN_WARNING}"
    return text


class CSVValidator:
    """
    Класс для валидации CSV файлов.
    """

    def __init__(self, max_columns: int = 10):
        """
        Инициализация валидатора.

        Args:
            max_columns: Максимальное рекомендуемое количество колонок
        """
        self.max_columns = max_columns

    def validate_file(self, file_path: str) -> ValidationResult:
        """
        Валидирует CSV файл: байты → кодировка → текст → validate_content.

        Args:
            file_path: Путь к файлу

        Returns:
            Результат валидации
        """
        result = ValidationResult(is_valid=True, errors=[], warnings=[])

        try:
            with open(file_path, 'rb') as file:
                raw = file.read()
        except OSError as e:
            result.add_error(_("Error reading file: {error}").format(error=e))
            return result

        encoding = detect_encoding_from_bytes(raw)
        if encoding is None:
            result.add_error(_("The data is not valid text (unsupported encoding or binary data)"))
            return result

        try:
            content = raw.decode(encoding)
        except UnicodeDecodeError:
            result.add_error(_("The data is not valid text (unsupported encoding or binary data)"))
            return result

        result = self.validate_content(content)
        result.encoding = encoding
        return result

    def validate_content(self, content: str) -> ValidationResult:
        """
        Валидирует CSV содержимое из строки.

        Args:
            content: Содержимое CSV в виде строки

        Returns:
            Результат валидации
        """
        logger.debug("Начало валидации содержимого CSV")

        result = ValidationResult(is_valid=True, errors=[], warnings=[])

        if not content.strip():
            logger.error("Содержимое пустое или содержит только пробельные символы")
            result.add_error(_("The content is empty"))
            return result

        if _CONTROL_CHARS_RE.search(content):
            logger.error("Содержимое содержит контрольные символы")
            result.add_error(_("The text contains control characters"))
            return result

        delim = detect_delimiter_from_content(content)
        result.delimiter = delim or ','

        rows = list(csv.reader(io.StringIO(content), delimiter=result.delimiter))
        if not rows:
            result.add_error(_("The content is empty"))
            return result

        column_count = len(rows[0])
        result.column_count = column_count
        result.row_count = len(rows)

        if column_count > self.max_columns:
            result.add_warning(_("Too many columns: {count}. Recommended: {maximum}").format(
                count=column_count, maximum=self.max_columns))

        ragged_rows = [i for i, row in enumerate(rows, start=1) if len(row) != column_count]
        if ragged_rows:
            result.add_warning(
                _("Warning: rows {rows} have a different number of columns than the first row").format(
                    rows=_format_row_numbers(ragged_rows)))

        empty_cell_rows = [i for i, row in enumerate(rows, start=1) if any(not cell.strip() for cell in row)]
        if empty_cell_rows:
            result.add_warning(_("Warning: empty cells in rows {rows}").format(
                rows=_format_row_numbers(empty_cell_rows)))

        if delim is None and len(rows) > 1:
            result.add_warning(
                _("Warning: the separator was not detected, ',' assumed. "
                  "If this is plain text, the import will be incorrect"))

        return result
