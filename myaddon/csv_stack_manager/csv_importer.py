"""
Модуль для импорта CSV файлов в Anki.
"""
import csv
import os
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum

from anki.collection import ImportCsvRequest, Collection
from aqt.utils import showInfo, showWarning

from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview, count_csv_rows
from utils.validation import CSVValidator, ValidationResult
from csv_stack_manager.settings_manager import SettingsManager


class ImportMode(Enum):
    """Режимы импорта CSV."""
    APPEND = "append"  # Добавлять к существующим карточкам
    UPDATE = "update"  # Обновлять существующие карточки
    REPLACE = "replace"  # Заменять существующие карточки


@dataclass
class ImportOptions:
    """Опции импорта CSV файла."""
    deck_id: int = 1  # ID целевой колоды
    import_mode: ImportMode = ImportMode.APPEND
    encoding: Optional[str] = None  # Кодировка (None для автоопределения)
    delimiter: Optional[str] = None  # Разделитель (None для автоопределения)
    is_html: bool = False  # Содержит ли файл HTML
    allow_duplicates: bool = False  # Разрешать дубликаты
    update_existing: bool = True  # Обновлять существующие карточки
    tags: List[str] = None  # Теги для добавления к карточкам
    
    def __post_init__(self):
        """Инициализация полей по умолчанию."""
        if self.tags is None:
            self.tags = []


@dataclass
class ImportResult:
    """Результат импорта CSV файла."""
    success: bool
    message: str
    imported_count: int = 0
    updated_count: int = 0
    skipped_count: int = 0
    error_count: int = 0
    errors: List[str] = None
    
    def __post_init__(self):
        """Инициализация полей по умолчанию."""
        if self.errors is None:
            self.errors = []


class CSVImporter:
    """
    Класс для импорта CSV файлов в Anki.
    """
    
    def __init__(self, collection: Collection):
        """
        Инициализация импортера.
        
        Args:
            collection: Коллекция Anki
        """
        self.collection = collection
        self.validator = CSVValidator()
        self.settings_manager = SettingsManager(collection)
    
    def validate_file(self, file_path: str) -> ValidationResult:
        """
        Валидирует CSV файл.
        
        Args:
            file_path: Путь к файлу
            
        Returns:
            Результат валидации
        """
        return self.validator.validate_file(file_path)
    
    def import_csv(self, file_path: str, options: ImportOptions, content: str = None) -> ImportResult:
        """
        Импортирует CSV файл в Anki.
        
        Args:
            file_path: Путь к файлу
            options: Опции импорта
            content: Содержимое CSV файла в виде строки (опционально)
            
        Returns:
            Результат импорта
        """
        result = ImportResult(success=False, message="Импорт не начат")
        
        try:
            # Если содержимое не передано, проверяем существование файла
            if content is None:
                if not os.path.exists(file_path):
                    result.message = f"Файл не найден: {file_path}"
                    return result
                
                # Определяем кодировку и разделитель, если они не указаны
                encoding = options.encoding or detect_encoding(file_path)
                delimiter = options.delimiter or detect_delimiter(file_path, encoding)
                
                # Валидируем файл
                validation_result = self.validate_file(file_path)
                if not validation_result.is_valid:
                    result.message = "Ошибка валидации CSV файла"
                    result.errors = validation_result.errors
                    return result
                
                # Получаем метаданные CSV
                metadata = self.collection.get_csv_metadata(
                    path=file_path,
                    delimiter=delimiter
                )
                
                # Создаем запрос на импорт
                request = ImportCsvRequest(
                    path=file_path,
                    metadata=metadata,
                    deck_id=options.deck_id,
                    allow_duplicates=options.allow_duplicates,
                    update_existing=options.update_existing
                )
                
                # Выполняем импорт
                response = self.collection.import_csv(request)
            else:
                # Работаем с переданным содержимым
                # Определяем разделитель, если он не указан
                delimiter = options.delimiter or detect_delimiter(content)
                
                # Валидируем содержимое
                validation_result = self.validator.validate_content(content)
                if not validation_result.is_valid:
                    result.message = "Ошибка валидации CSV содержимого"
                    result.errors = validation_result.errors
                    return result
                
                # Создаем временный файл для импорта
                import tempfile
                with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
                    temp_file.write(content)
                    temp_file_path = temp_file.name
                
                try:
                    # Получаем метаданные CSV
                    metadata = self.collection.get_csv_metadata(
                        path=temp_file_path,
                        delimiter=delimiter
                    )
                    
                    # Создаем запрос на импорт
                    request = ImportCsvRequest(
                        path=temp_file_path,
                        metadata=metadata,
                        deck_id=options.deck_id,
                        allow_duplicates=options.allow_duplicates,
                        update_existing=options.update_existing
                    )
                    
                    # Выполняем импорт
                    response = self.collection.import_csv(request)
                finally:
                    # Удаляем временный файл
                    os.unlink(temp_file_path)
            
            # Формируем результат
            result.success = True
            result.message = "Импорт выполнен успешно"
            result.imported_count = response.log.new
            result.updated_count = response.log.updated
            result.skipped_count = response.log.skipped
            result.error_count = response.log.duplicates
            
            # Добавляем теги к импортированным карточкам
            if options.tags:
                self._add_tags_to_imported_cards(options.tags, response.log.new)
            
        except Exception as e:
            result.success = False
            result.message = f"Ошибка при импорте: {str(e)}"
            result.errors.append(str(e))
        
        return result
    
    def preview_import(self, file_path: str, options: ImportOptions, content: str = None, max_preview_lines: int = 5) -> Tuple[List[str], ValidationResult]:
        """
        Создает предпросмотр импорта.
        
        Args:
            file_path: Путь к файлу
            options: Опции импорта
            content: Содержимое CSV файла в виде строки (опционально)
            max_preview_lines: Максимальное количество строк для предпросмотра
            
        Returns:
            Кортеж (строки предпросмотра, результат валидации)
        """
        if content is None:
            # Работаем с файлом на диске
            # Определяем кодировку и разделитель
            encoding = options.encoding or detect_encoding(file_path)
            delimiter = options.delimiter or detect_delimiter(file_path, encoding)
            
            # Получаем предпросмотр
            preview_lines, _, _ = read_csv_preview(
                file_path,
                max_lines=max_preview_lines,
                encoding=encoding,
                delimiter=delimiter
            )
            
            # Валидируем файл
            validation_result = self.validate_file(file_path)
        else:
            # Работаем с переданным содержимым
            # Определяем разделитель
            delimiter = options.delimiter or detect_delimiter(content)
            
            # Получаем предпросмотр из содержимого
            preview_lines = []
            if content:
                lines = content.split('\n')
                for i, line in enumerate(lines[:max_preview_lines]):
                    if line.strip():
                        preview_lines.append(line)
            
            # Валидируем содержимое
            validation_result = self.validator.validate_content(content)
        
        return preview_lines, validation_result
    
    def get_deck_info(self, deck_id: int) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о колоде.
        
        Args:
            deck_id: ID колоды
            
        Returns:
            Информация о колоде или None если колода не найдена
        """
        deck_list = self.settings_manager.get_deck_list()
        for deck in deck_list:
            if deck["id"] == deck_id:
                return deck
        return None
    
    def get_all_decks(self) -> List[Dict[str, Any]]:
        """
        Получает список всех колод.
        
        Returns:
            Список колод
        """
        return self.settings_manager.get_deck_list()
    
    def _add_tags_to_imported_cards(self, tags: List[str], note_ids: List[int]) -> None:
        """
        Добавляет теги к импортированным карточкам.
        
        Args:
            tags: Список тегов
            note_ids: ID импортированных заметок
        """
        try:
            for note_id in note_ids:
                note = self.collection.get_note(note_id)
                for tag in tags:
                    note.add_tag(tag)
                self.collection.update_note(note)
        except Exception as e:
            # Логируем ошибку, но не прерываем импорт
            print(f"Ошибка при добавлении тегов: {e}")