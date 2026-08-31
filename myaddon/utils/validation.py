"""
Модуль для валидации данных CSV.
"""
import csv
import re
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass

from localization import _
from utils.file_utils import detect_encoding, detect_delimiter, detect_delimiter_from_content
from logger_builder.logger_builder import get_logger

logger = get_logger("validation")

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


class CSVValidator:
    """
    Класс для валидации CSV файлов.
    """
    
    def __init__(self, min_columns: int = 2, max_columns: int = 10):
        """
        Инициализация валидатора.
        
        Args:
            min_columns: Минимальное количество колонок
            max_columns: Максимальное количество колонок
        """
        self.min_columns = min_columns
        self.max_columns = max_columns
    
    def validate_file_basic(self, file_path: str) -> ValidationResult:
        """
        Выполняет базовую валидацию CSV файла.
        
        Args:
            file_path: Путь к файлу
            
        Returns:
            Результат валидации
        """
        result = ValidationResult(is_valid=True, errors=[], warnings=[])
        
        try:
            # Проверяем существование файла
            import os
            if not os.path.exists(file_path):
                result.add_error(_("File does not exist"))
                return result
            
            # Проверяем размер файла
            if os.path.getsize(file_path) == 0:
                result.add_error(_("The file is empty"))
                return result
            
            # Проверяем читаемость файла
            encoding = detect_encoding(file_path)
            result.encoding = encoding
            
            # Пытаемся прочитать первую строку
            with open(file_path, 'r', encoding=encoding) as file:
                reader = csv.reader(file)
                try:
                    first_row = next(reader)
                    result.column_count = len(first_row)
                except StopIteration:
                    result.add_error(_("The file contains no data"))
                except Exception as e:
                    result.add_error(_("Error reading file: {error}").format(error=str(e)))
                
        except Exception as e:
            result.add_error(_("Error validating file: {error}").format(error=str(e)))
        
        return result
    
    def validate_file(self, file_path: str, enable_extended_validation: bool = False) -> ValidationResult:
        """
        Валидирует CSV файл.
        
        Args:
            file_path: Путь к файлу
            enable_extended_validation: Включить расширенную валидацию (по умолчанию False)
            
        Returns:
            Результат валидации
        """
        # Если расширенная валидация отключена, используем базовую проверку
        if not enable_extended_validation:
            return self.validate_file_basic(file_path)
        
        result = ValidationResult(is_valid=True, errors=[], warnings=[])
        
        try:
            # Определяем кодировку и разделитель
            encoding = detect_encoding(file_path)
            delimiter = detect_delimiter(file_path)
            
            result.encoding = encoding
            result.delimiter = delimiter
            
            # Читаем файл для валидации
            with open(file_path, 'r', encoding=encoding) as file:
                reader = csv.reader(file, delimiter=delimiter)
                
                # Проверяем, что файл не пустой
                try:
                    first_row = next(reader)
                except StopIteration:
                    result.add_error(_("The file is empty"))
                    return result
                
                # Проверяем количество колонок в первой строке
                column_count = len(first_row)
                result.column_count = column_count
                
                if column_count < self.min_columns:
                    result.add_error(_("Too few columns: {count}. Minimum: {minimum}").format(
                        count=column_count, minimum=self.min_columns))
                
                if column_count > self.max_columns:
                    result.add_warning(_("Too many columns: {count}. Recommended: {maximum}").format(
                        count=column_count, maximum=self.max_columns))
                
                # Проверяем содержимое первой строки
                self._validate_row(first_row, 1, result)
                
                # Подсчитываем строки и проверяем остальные
                row_count = 1  # Уже прочитали первую строку
                
                for i, row in enumerate(reader, start=2):
                    row_count += 1
                    
                    # Проверяем количество колонок
                    if len(row) != column_count:
                        result.add_warning(
                            _("Row {row}: The number of columns ({count}) differs from the first row ({first})").format(
                                row=i, count=len(row), first=column_count))
                    
                    # Проверяем содержимое строки
                    self._validate_row(row, i, result)
                
                result.row_count = row_count
                
                # Проверяем, что в файле есть данные
                if row_count == 0:
                    result.add_error(_("The file contains no data"))
            
        except UnicodeDecodeError:
            result.add_error(_("Failed to decode the file"))
        except Exception as e:
            result.add_error(_("Error reading file: {error}").format(error=str(e)))
        
        return result
    
    def validate_content(self, content: str, enable_extended_validation: bool = False) -> ValidationResult:
        """
        Валидирует CSV содержимое из строки.
        
        Args:
            content: Содержимое CSV в виде строки
            enable_extended_validation: Включить расширенную валидацию (по умолчанию False)
            
        Returns:
            Результат валидации
        """

        logger.debug("Начало валидации содержимого CSV")
        logger.debug(f"Длина содержимого: {len(content)} символов")
        logger.debug(f"Расширенная валидация: {enable_extended_validation}")
        
        result = ValidationResult(is_valid=True, errors=[], warnings=[])
        
        # Базовая проверка на пустое содержимое
        if not content or not content.strip():
            logger.error("Содержимое пустое или содержит только пробельные символы")
            result.add_error(_("The content is empty"))
            return result
        
        # Если расширенная валидация отключена, выполняем только базовую проверку
        if not enable_extended_validation:
            try:
                logger.debug("Выполнение базовой валидации")
                # Определяем разделитель
                delimiter = detect_delimiter_from_content(content)
                result.delimiter = delimiter
                logger.debug(f"Определен разделитель: {delimiter}")
                
                # Разбиваем содержимое на строки
                lines = content.split('\n')
                # Удаляем пустые строки в конце
                while lines and not lines[-1].strip():
                    lines.pop()
                
                logger.debug(f"Количество строк в содержимом: {len(lines)}")
                
                # Создаем reader для базовой проверки
                reader = csv.reader(lines, delimiter=delimiter)
                
                # Проверяем, что содержимое не пустое
                try:
                    first_row = next(reader)
                    result.column_count = len(first_row)
                    result.row_count = len(lines)
                    logger.debug(f"Количество колонок в первой строке: {result.column_count}")
                    logger.debug(f"Первая строка: {first_row}")
                except StopIteration:
                    logger.error("Содержимое не содержит данных")
                    result.add_error(_("The content contains no data"))
                except Exception as e:
                    logger.exception(f"Ошибка при чтении первой строки: {e}", exc_info=True)
                    result.add_error(_("Error validating content: {error}").format(error=str(e)))
                    
            except Exception as e:
                logger.exception(f"Ошибка при валидации содержимого: {e}", exc_info=True)
                result.add_error(_("Error validating content: {error}").format(error=str(e)))
            
            return result
        
        # Расширенная валидация
        try:
            # Определяем разделитель
            delimiter = detect_delimiter_from_content(content)
            result.delimiter = delimiter
            
            # Разбиваем содержимое на строки
            lines = content.split('\n')
            # Удаляем пустые строки в конце
            while lines and not lines[-1].strip():
                lines.pop()
            
            if not lines:
                result.add_error(_("The content is empty"))
                return result
            
            # Создаем reader для валидации
            reader = csv.reader(lines, delimiter=delimiter)
            
            # Проверяем, что содержимое не пустое
            try:
                first_row = next(reader)
            except StopIteration:
                result.add_error(_("The content contains no data"))
                return result
            
            # Проверяем количество колонок в первой строке
            column_count = len(first_row)
            result.column_count = column_count
            
            if column_count < self.min_columns:
                result.add_error(_("Too few columns: {count}. Minimum: {minimum}").format(
                    count=column_count, minimum=self.min_columns))
            
            if column_count > self.max_columns:
                result.add_warning(_("Too many columns: {count}. Recommended: {maximum}").format(
                    count=column_count, maximum=self.max_columns))
            
            # Проверяем содержимое первой строки
            self._validate_row(first_row, 1, result)
            
            # Подсчитываем строки и проверяем остальные
            row_count = 1  # Уже прочитали первую строку
            
            for i, row in enumerate(reader, start=2):
                row_count += 1
                
                # Проверяем количество колонок
                if len(row) != column_count:
                    result.add_warning(
                        _("Row {row}: The number of columns ({count}) differs from the first row ({first})").format(
                            row=i, count=len(row), first=column_count))
                
                # Проверяем содержимое строки
                self._validate_row(row, i, result)
            
            result.row_count = row_count
            
            # Проверяем, что в содержимом есть данные
            if row_count == 0:
                result.add_error(_("The content contains no data"))
                
        except Exception as e:
            result.add_error(_("Error validating content: {error}").format(error=str(e)))
        
        return result
    
    def _validate_row(self, row: List[str], row_number: int, result: ValidationResult) -> None:
        """
        Валидирует отдельную строку.
        
        Args:
            row: Строка CSV
            row_number: Номер строки
            result: Объект для сохранения результатов валидации
        """
        # Проверяем, что все ячейки не пустые
        empty_cells = [i for i, cell in enumerate(row) if not cell.strip()]
        if empty_cells:
            result.add_warning(_("Row {row}: Empty cells in columns: {columns}").format(
                row=row_number, columns=', '.join(map(str, empty_cells))))
        
        # Проверяем на потенциальные проблемы с HTML (для Anki)
        for i, cell in enumerate(row):
            # Проверяем на незакрытые HTML теги
            if self._has_unclosed_html_tags(cell):
                result.add_warning(_("Row {row}, column {column}: Unclosed HTML tags detected").format(
                    row=row_number, column=i + 1))
            
            # Проверяем на потенциально проблемные символы
            if self._has_problematic_characters(cell):
                result.add_warning(_("Row {row}, column {column}: Potentially problematic characters detected").format(
                    row=row_number, column=i + 1))
    
    def _has_unclosed_html_tags(self, text: str) -> bool:
        """
        Проверяет, есть ли в тексте незакрытые HTML теги.
        
        Args:
            text: Текст для проверки
            
        Returns:
            True если есть незакрытые теги
        """
        # Простая проверка на незакрытые теги
        open_tags = re.findall(r'<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>', text)
        close_tags = re.findall(r'</([a-zA-Z][a-zA-Z0-9]*)>', text)
        
        # Удаляем самозакрывающиеся теги
        open_tags = [tag for tag in open_tags if not re.search(r'\s*/\s*>', text)]
        
        return len(open_tags) != len(close_tags)
    
    def _has_problematic_characters(self, text: str) -> bool:
        """
        Проверяет, есть ли в тексте потенциально проблемные символы.
        
        Args:
            text: Текст для проверки
            
        Returns:
            True если есть проблемные символы
        """
        # Проверяем на символы, которые могут вызвать проблемы в Anki
        problematic_chars = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05', '\x06', '\x07', '\x08', '\x0b', '\x0c', '\x0e', '\x0f']
        
        return any(char in text for char in problematic_chars)


def validate_csv_structure(file_path: str, min_columns: int = 2, max_columns: int = 10) -> Tuple[bool, List[str]]:
    """
    Простая функция для валидации структуры CSV файла.
    
    Args:
        file_path: Путь к файлу
        min_columns: Минимальное количество колонок
        max_columns: Максимальное количество колонок
        
    Returns:
        Кортеж (валиден ли файл, список ошибок)
    """
    validator = CSVValidator(min_columns, max_columns)
    result = validator.validate_file(file_path)
    
    return result.is_valid, result.errors + result.warnings