"""
Module for validating CSV data.

Validation is a rough filter at stack creation points:
hard failures only for empty, non-text content and control characters;
everything else is warnings.
"""
import csv
import io
import re
from typing import List
from dataclasses import dataclass

from localization import _
from utils.file_utils import detect_delimiter_from_content, detect_encoding_from_bytes
from logger_builder import get_logger

logger = get_logger("validation")

_CONTROL_CHARS_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
_MAX_ROWS_IN_WARNING = 10


@dataclass
class ValidationResult:
    """
    CSV file validation result.
    """
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    row_count: int = 0
    column_count: int = 0
    encoding: str = ""
    delimiter: str = ""

    def add_error(self, error: str) -> None:
        """Adds a validation error."""
        self.errors.append(error)
        self.is_valid = False

    def add_warning(self, warning: str) -> None:
        """Adds a validation warning."""
        self.warnings.append(warning)


def _format_row_numbers(rows: List[int]) -> str:
    """
    Formats row numbers for a warning: the first 10 numbers,
    with a '+N' suffix if there are more.
    """
    text = ", ".join(str(row) for row in rows[:_MAX_ROWS_IN_WARNING])
    if len(rows) > _MAX_ROWS_IN_WARNING:
        text += f" +{len(rows) - _MAX_ROWS_IN_WARNING}"
    return text


class CSVValidator:
    """
    Class for validating CSV files.
    """

    def __init__(self, max_columns: int = 10):
        """
        Initialize the validator.

        Args:
            max_columns: Maximum recommended number of columns
        """
        self.max_columns = max_columns

    def validate_file(self, file_path: str) -> ValidationResult:
        return self.read_and_validate(file_path)[1]

    def read_and_validate(self, file_path: str) -> tuple[str, ValidationResult]:
        """Return the same decoded text that was validated for storage."""
        result = ValidationResult(is_valid=True, errors=[], warnings=[])

        try:
            with open(file_path, 'rb') as file:
                raw = file.read()
        except OSError as e:
            result.add_error(_("Error reading file: {error}").format(error=e))
            return "", result

        encoding = detect_encoding_from_bytes(raw)
        if encoding is None:
            result.add_error(_("The data is not valid text (unsupported encoding or binary data)"))
            return "", result

        try:
            content = raw.decode(encoding)
        except UnicodeDecodeError:
            result.add_error(_("The data is not valid text (unsupported encoding or binary data)"))
            return "", result

        result = self.validate_content(content)
        result.encoding = encoding
        return content, result

    def validate_content(self, content: str) -> ValidationResult:
        """
        Validates CSV content from a string.

        Args:
            content: CSV content as a string

        Returns:
            Validation result
        """
        logger.debug("Starting CSV content validation")

        result = ValidationResult(is_valid=True, errors=[], warnings=[])

        if not content.strip():
            logger.error("The content is empty or contains only whitespace characters")
            result.add_error(_("The content is empty"))
            return result

        if _CONTROL_CHARS_RE.search(content):
            logger.error("The content contains control characters")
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
