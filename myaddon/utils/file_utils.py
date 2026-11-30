"""
CSV utils
"""
import codecs
import csv
import re
from typing import Tuple, Optional, List

# import chardet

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
    STUB! Determine encoding

    Args:
        raw: bytes of content

    Returns:
        None if can't determine
    """
    return 'utf-8'  # TODO better encoding stuff


def detect_encoding(file_path: str) -> Optional[str]:
    """
    determine encoding by 64 kb

    Args:
        file_path: path to file

    Returns:
        Encoding/None if can't determine
    """
    try:
        with open(file_path, 'rb') as file:
            raw = file.read(_ENCODING_SNIFF_SIZE)
        return detect_encoding_from_bytes(raw)
    except Exception:
        logger.warning(f"Couldn't determine encoding {file_path}")
        return None


def detect_delimiter(file_path: str, encoding: Optional[str] = None) -> str:
    """
    Determine separator in CSV-file

    Args:
        file_path: path to file
        encoding: file encoding (detect automatically if None)

    Returns:
        Separator (e.g. ',', ';', '\t'); ',' if couldn't determine
    """
    if encoding is None:
        encoding = detect_encoding(file_path) or 'utf-8'

    with open(file_path, 'r', encoding=encoding) as file:
        sample = file.read(1024)

    return detect_delimiter_from_content(sample) or ','


def detect_delimiter_from_content(content: str) -> Optional[str]:
    """
    Determines the delimiter in CSV content.

    Sniffs lines individually: the first ~20 non-empty lines for long
    content or all lines if it is shorter than 2000 characters. The delimiter
    is returned only if all successful sniffs agree and there is at least one.

    Args:
        content: CSV content as a string

    Returns:
        Delimiter (e.g. ',', ';', '\t') or None if the delimiter was not determined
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
    Reads a CSV file preview.
    
    Args:
        file_path: Path to the file
        max_lines: Maximum number of preview lines (None for all)
        encoding: File encoding (if None, it will be detected automatically)
        delimiter: Delimiter (if None, it will be detected automatically)
        
    Returns:
        List of preview lines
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
    Counts the number of rows in a CSV file.
    
    Args:
        file_path: Path to the file
        encoding: File encoding (if None, it will be detected automatically)
        delimiter: Delimiter (if None, it will be detected automatically)
        
    Returns:
        Number of rows in the file
    """

    logger.debug(f"Starting row counting in the file: {file_path}")
    
    if encoding is None:
        encoding = detect_encoding(file_path) or 'utf-8'
        logger.debug(f"File encoding detected: {encoding}")
    
    if delimiter is None:
        delimiter = detect_delimiter(file_path)
        logger.debug(f"File delimiter detected: {delimiter}")
    
    row_count = 0
    
    try:
        logger.debug(f"Trying to read the file with encoding {encoding} and delimiter {delimiter}")
        with open(file_path, 'r', encoding=encoding) as file:
            reader = csv.reader(file, delimiter=delimiter)
            for row in reader:
                row_count += 1
        logger.debug(f"Successfully counted rows: {row_count}")
    except Exception as e:
        logger.warning(f"Failed to read the file with encoding {encoding}: {e}")
        try:
            logger.debug("Trying to read the file with the default encoding (utf-8)")
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                for row in reader:
                    row_count += 1
            logger.debug(f"Successfully counted rows with the default encoding: {row_count}")
        except Exception as e2:
            logger.error(f"Failed to read the file as CSV: {e2}")
            raise ValueError(_("Failed to read the file as CSV: {error}").format(error=e))
    
    return row_count


def validate_csv_file(file_path: str) -> Tuple[bool, str]:
    """
    check if file is valid csv
    
    Args:
        file_path: path to file
        
    Returns:
        Tuple[is_file_valid, error_msg]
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
