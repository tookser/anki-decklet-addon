"""
Утилиты для работы с файлами CSV.
"""
import codecs
import csv
import re
from typing import Tuple, Optional, List

import chardet

from localization import _
from logger_builder.logger_builder import get_logger

logger = get_logger("file_utils")

_ENCODING_SNIFF_SIZE = 65536
_SHORT_CONTENT_LENGTH = 2000
_MAX_SNIFF_LINES = 20
_SNIFF_DELIMITERS = ',;\t|'

_CONTROL_CHARS_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')

_BOM_ENCODINGS = (
    (codecs.BOM_UTF32_LE, "utf-32"),
    (codecs.BOM_UTF32_BE, "utf-32"),
    (codecs.BOM_UTF16_LE, "utf-16"),
    (codecs.BOM_UTF16_BE, "utf-16"),
    (codecs.BOM_UTF8, "utf-8-sig"),
)


def detect_encoding_from_bytes(raw: bytes) -> Optional[str]:
    """
    Определяет кодировку по байтам содержимого.

    Порядок: BOM → utf-8 (strict) → chardet с проверкой strict-декодирования
    и отсутствия контрольных символов в результате.

    Args:
        raw: Байты содержимого

    Returns:
        Кодировка (например, 'utf-8', 'windows-1251') или None,
        если данные не являются декодируемым текстом
    """
    candidates: List[str] = []
    for bom, encoding in _BOM_ENCODINGS:
        if raw.startswith(bom):
            candidates.append(encoding)
            break
    candidates.append("utf-8")

    for encoding in candidates:
        try:
            raw.decode(encoding)
            return encoding
        except (UnicodeDecodeError, LookupError):
            continue

    detected = chardet.detect(raw).get("encoding")
    if detected:
        try:
            text = raw.decode(detected)
        except (UnicodeDecodeError, LookupError):
            return None
        if _CONTROL_CHARS_RE.search(text) is None:
            return detected
    return None


def detect_encoding(file_path: str) -> Optional[str]:
    """
    Определяет кодировку файла по первым 64 КБ.

    Args:
        file_path: Путь к файлу

    Returns:
        Кодировка или None, если определить не удалось
    """
    try:
        with open(file_path, 'rb') as file:
            raw = file.read(_ENCODING_SNIFF_SIZE)
        return detect_encoding_from_bytes(raw)
    except Exception:
        logger.warning(f"Не удалось определить кодировку файла: {file_path}")
        return None


def detect_delimiter(file_path: str, encoding: Optional[str] = None) -> str:
    """
    Определяет разделитель в CSV файле.

    Args:
        file_path: Путь к файлу
        encoding: Кодировка файла (если None, будет определена автоматически)

    Returns:
        Разделитель (например, ',', ';', '\t'); ',' если определить не удалось
    """
    if encoding is None:
        encoding = detect_encoding(file_path) or 'utf-8'

    with open(file_path, 'r', encoding=encoding) as file:
        sample = file.read(1024)

    return detect_delimiter_from_content(sample) or ','


def detect_delimiter_from_content(content: str) -> Optional[str]:
    """
    Определяет разделитель в CSV содержимом.

    Сниффает строки по отдельности: первые ~20 непустых строк для длинного
    содержимого или все строки, если оно короче 2000 символов. Разделитель
    возвращается, только если все успешные сниффы согласованы и их хотя бы один.

    Args:
        content: Содержимое CSV в виде строки

    Returns:
        Разделитель (например, ',', ';', '\t') или None, если разделитель не определён
    """
    lines = content.splitlines()
    if len(content) >= _SHORT_CONTENT_LENGTH:
        lines = [line for line in lines if line.strip()][:_MAX_SNIFF_LINES]

    delimiters: List[str] = []
    for line in lines:
        if not line.strip():
            continue
        try:
            dialect = csv.Sniffer().sniff(line, delimiters=_SNIFF_DELIMITERS)
        except csv.Error:
            continue
        delimiters.append(dialect.delimiter)

    if delimiters and len(set(delimiters)) == 1:
        return delimiters[0]
    return None


def read_csv_preview(file_path: str, max_lines: Optional[int] = None, encoding: Optional[str] = None, delimiter: Optional[str] = None) -> List[str]:
    """
    Читает превью CSV файла.
    
    Args:
        file_path: Путь к файлу
        max_lines: Максимальное количество строк для превью
        encoding: Кодировка файла (если None, будет определена автоматически)
        delimiter: Разделитель (если None, будет определен автоматически)
        
    Returns:
        Список строк превью
    """
    if encoding is None:
        encoding = detect_encoding(file_path) or 'utf-8'
    
    if delimiter is None:
        delimiter = detect_delimiter(file_path)
    
    preview_lines = []
    
    try:
        with open(file_path, 'r', encoding=encoding) as file:
            reader = csv.reader(file, delimiter=delimiter)
            
            for i, row in enumerate(reader):
                if max_lines is not None and i >= max_lines:
                    break
                preview_lines.append("\t".join(row))
                
    except Exception as e:
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                
                for i, row in enumerate(reader):
                    if max_lines is not None and i >= max_lines:
                        break
                    preview_lines.append("\t".join(row))
        except Exception:
            raise ValueError(_("Failed to read the file as CSV: {error}").format(error=e))
    
    return preview_lines


def count_csv_rows(file_path: str, encoding: Optional[str] = None, delimiter: Optional[str] = None) -> int:
    """
    Подсчитывает количество строк в CSV файле.
    
    Args:
        file_path: Путь к файлу
        encoding: Кодировка файла (если None, будет определена автоматически)
        delimiter: Разделитель (если None, будет определен автоматически)
        
    Returns:
        Количество строк в файле
    """

    logger.debug(f"Начало подсчета строк в файле: {file_path}")
    
    if encoding is None:
        encoding = detect_encoding(file_path) or 'utf-8'
        logger.debug(f"Определена кодировка файла: {encoding}")
    
    if delimiter is None:
        delimiter = detect_delimiter(file_path)
        logger.debug(f"Определен разделитель файла: {delimiter}")
    
    row_count = 0
    
    try:
        logger.debug(f"Попытка чтения файла с кодировкой {encoding} и разделителем {delimiter}")
        with open(file_path, 'r', encoding=encoding) as file:
            reader = csv.reader(file, delimiter=delimiter)
            for _ in reader:
                row_count += 1
        logger.debug(f"Успешно подсчитано строк: {row_count}")
    except Exception as e:
        logger.warning(f"Не удалось прочитать файл с кодировкой {encoding}: {e}")
        try:
            logger.debug("Попытка чтения файла с кодировкой по умолчанию (utf-8)")
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                for _ in reader:
                    row_count += 1
            logger.debug(f"Успешно подсчитано строк с кодировкой по умолчанию: {row_count}")
        except Exception as e2:
            logger.error(f"Не удалось прочитать файл как CSV: {e2}")
            raise ValueError(_("Failed to read the file as CSV: {error}").format(error=e))
    
    return row_count


def validate_csv_file(file_path: str) -> Tuple[bool, str]:
    """
    Проверяет, является ли файл валидным CSV.
    
    Args:
        file_path: Путь к файлу
        
    Returns:
        Кортеж (валиден ли файл, сообщение об ошибке)
    """
    try:
        from utils.validation import CSVValidator

        validator = CSVValidator()
        result = validator.validate_file(file_path)

        if result.is_valid:
            return True, ""
        error_msg = result.errors[0] if result.errors else _("CSV file validation error")
        return False, error_msg

    except Exception as e:
        return False, _("Error validating the CSV file: {error}").format(error=e)
