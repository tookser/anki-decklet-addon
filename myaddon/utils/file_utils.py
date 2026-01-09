"""
Утилиты для работы с файлами CSV.
"""
import csv
from typing import Tuple, Optional, List
from logger_builder.logger_builder import get_logger

logger = get_logger("file_utils")

def detect_encoding(file_path: str) -> str:
    """
    Определяет кодировку файла.
    
    Args:
        file_path: Путь к файлу
        
    Returns:
        Кодировка файла (например, 'utf-8', 'cp1251')
    """
    try:
        with open(file_path, 'rb') as file:
            # raw_data = file.read(10240)  # Читаем первые 10 КБ
            # result = chardet.detect(raw_data)
            # return result['encoding'] or 'utf-8'
            return 'utf-8'
    except Exception:
        # В случае ошибки возвращаем кодировку по умолчанию
        return 'utf-8'


def detect_delimiter(file_path: str, encoding: Optional[str] = None) -> str:
    """
    Определяет разделитель в CSV файле.
    
    Args:
        file_path: Путь к файлу
        encoding: Кодировка файла (если None, будет определена автоматически)
        
    Returns:
        Разделитель (например, ',', ';', '\t')
    """
    if encoding is None:
        encoding = detect_encoding(file_path)
    
    try:
        with open(file_path, 'r', encoding=encoding) as file:
            # Читаем небольшую часть файла для анализа
            sample = file.read(1024)
            file.seek(0)
            
            # Пытаемся определить диалект CSV
            dialect = csv.Sniffer().sniff(sample, delimiters=',;\t|')
            return dialect.delimiter
    except Exception:
        # Если не удалось определить разделитель, используем запятую по умолчанию
        return ','


def detect_delimiter_from_content(content: str) -> str:
    """
    Определяет разделитель в CSV содержимом.
    
    Args:
        content: Содержимое CSV в виде строки
        
    Returns:
        Разделитель (например, ',', ';', '\t')
    """
    try:
        # Пытаемся определить диалект CSV
        dialect = csv.Sniffer().sniff(content, delimiters=',;\t|')
        return dialect.delimiter
    except Exception:
        # Если не удалось определить разделитель, используем запятую по умолчанию
        return ','


def read_csv_preview(file_path: str, max_lines: Optional[int] = None, encoding: Optional[str] = None, delimiter: Optional[str] = None) -> List[str]:
    """
    Читает превью CSV файла.
    
    Args:
        file_path: Путь к файлу
        max_lines: Максимальное количество строк для превью
        encoding: Кодировка файла (если None, будет определена автоматически)
        delimiter: Разделитель (если None, будет определен автоматически)
        
    Returns:
        Кортеж (список строк превью, кодировка, разделитель)
    """
    if encoding is None:
        encoding = detect_encoding(file_path)
    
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
        # Если не удалось прочитать файл с определенными параметрами,
        # пробуем с кодировкой по умолчанию
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                
                for i, row in enumerate(reader):
                    if max_lines is not None and i >= max_lines:
                        break
                    preview_lines.append("\t".join(row))
        except Exception:
            raise ValueError(f"Не удалось прочитать файл как CSV: {e}")
    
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
        encoding = detect_encoding(file_path)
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
        # Если не удалось прочитать файл с определенными параметрами,
        # пробуем с кодировкой по умолчанию
        try:
            logger.debug("Попытка чтения файла с кодировкой по умолчанию (utf-8)")
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                for _ in reader:
                    row_count += 1
            logger.debug(f"Успешно подсчитано строк с кодировкой по умолчанию: {row_count}")
        except Exception as e2:
            logger.error(f"Не удалось прочитать файл как CSV: {e2}")
            raise ValueError(f"Не удалось прочитать файл как CSV: {e}")
    
    return row_count


def validate_csv_file(file_path: str) -> Tuple[bool, str]:
    """
    Проверяет, является ли файл валидным CSV.
    
    Args:
        file_path: Путь к файлу
        
    Returns:
        Кортеж (валиден ли файл, сообщение об ошибке)
    """
    # TODO убрать это
    try:
        # Импортируем и используем базовую валидацию из validation.py
        from utils.validation import CSVValidator
        
        validator = CSVValidator()
        result = validator.validate_file_basic(file_path)
        
        if result.is_valid:
            return True, ""
        else:
            # Возвращаем первую ошибку, если она есть
            error_msg = result.errors[0] if result.errors else "Ошибка валидации CSV файла"
            return False, error_msg
            
    except Exception as e:
        return False, f"Ошибка при валидации CSV файла: {e}"