"""
Модуль для импорта CSV файлов в Anki.
"""
import csv
import logging
import os
import tempfile
from typing import List, Optional, Dict, Any, Tuple, Union
from dataclasses import dataclass
from enum import Enum

from anki.collection import ImportCsvRequest, Collection, CsvMetadata
# from anki.import_export_pb2 import CsvMetadata
from aqt.utils import showInfo, showWarning
from aqt.qt import QApplication

from logger_builder import get_logger
from localization import _
from utils.file_utils import detect_encoding, detect_delimiter, detect_delimiter_from_content, read_csv_preview, count_csv_rows
from utils.validation import CSVValidator, ValidationResult
from csv_stack_manager.settings_manager import SettingsManager

logger = get_logger("csv_importer")

class ImportMode(Enum):  # TODO deprecate
    """Режимы импорта CSV."""
    APPEND = "append"  # Добавлять к существующим карточкам
    UPDATE = "update"  # Обновлять существующие карточки
    REPLACE = "replace"  # Заменять существующие карточки



@dataclass
class ImportOptions:  # TODO deprecate
    """Опции импорта CSV файла."""
    deck_id: int = 1  # ID целевой колоды
    import_mode: ImportMode = ImportMode.APPEND
    encoding: Optional[str] = None  # Кодировка (None для автоопределения)
    delimiter: Optional[str] = None  # Разделитель (None для автоопределения)
    is_html: bool = False  # Содержит ли файл HTML
    allow_duplicates: bool = False  # Разрешать дубликаты
    update_existing: bool = True  # Обновлять существующие карточки
    tags: Optional[List[str]] = None  # Теги для добавления к карточкам
    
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
    errors: Optional[List[str]] = None
    
    def __post_init__(self):
        """Инициализация полей по умолчанию."""
        if self.errors is None:
            self.errors = []
# CsvMetadata.
# t = CsvMetadata(
#     delimiter=CsvMetadata.Delimiter.TAB,
#     # delimiter=CsvMetadata.Delimiter.COMMA,
#
# force_delimiter = False,
# # global_tags: collections.abc.Iterable[builtins.str] | None = ...,
# # updated_tags: collections.abc.Iterable[builtins.str] | None = ...,
# dupe_resolution = CsvMetadata.DupeResolution.DUPLICATE,
#     is_html=False,
#     force_is_html=False,
#     match_scope=CsvMetadata.MatchScope.NOTETYPE_AND_DECK,
# column_labels=None,
# # column_labels: collections.abc.Iterable[builtins.str] | None = ...,
# global_notetype=CsvMetadata.MappedNotetype
# global_notetype: global___CsvMetadata.MappedNotetype | None = ...,
#
# deck_id: builtins.int = ...,
# # deck_column: builtins.int = ...,
# # notetype_column: builtins.int = ...,
# # tags_column: builtins.int = ...,
# # preview: collections.abc.Iterable[anki.generic_pb2.StringList] | None = ...,
# # guid_column: builtins.int = ...,
#
# )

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
    
    def import_csv(self, options: ImportOptions, content: str) -> ImportResult:
        """
        Импортирует CSV файл в Anki.
        
        Args:
            options: Опции импорта
            content: Содержимое CSV файла в виде строки (опционально)
            
        Returns:
            Результат импорта
        """
        result = ImportResult(success=False, message=_("Import has not started"))
        
        try:
            # Если содержимое не передано, проверяем существование файла
            # if content is None:
            #     if not os.path.exists(file_path):
            #         result.message = f"Файл не найден: {file_path}"
            #         return result
            #
            #     # Определяем кодировку и разделитель, если они не указаны
            #     encoding = options.encoding or detect_encoding(file_path)
            #     delimiter = options.delimiter or detect_delimiter(file_path, encoding)
            #
            #     # Валидируем файл
            #     validation_result = self.validate_file(file_path)
            #     if not validation_result.is_valid:
            #         result.message = "Ошибка валидации CSV файла"
            #         result.errors = validation_result.errors
            #         return result
            #
            #     # Получаем метаданные CSV
            #     metadata = self.collection.get_csv_metadata(
            #         path=file_path,
            #         delimiter=None
            #     )
            #
            #     # Создаем запрос на импорт
            #     request = ImportCsvRequest(
            #         path=file_path,
            #         metadata=metadata
            #     )
            #
            #     # Выполняем импорт
            #     response = self.collection.import_csv(request)
            # else:
            # Работаем с переданным содержимым
            # Определяем разделитель, если он не указан

            # Валидируем содержимое
            validation_result = self.validator.validate_content(content)
            if not validation_result.is_valid:
                result.message = _("CSV content validation error")
                result.errors = validation_result.errors
                return result

            # Создаем временный файл для импорта
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
                temp_file.write(content)
                temp_file_path = temp_file.name

            try:
                # Получаем метаданные CSV
                metadata = self.collection.get_csv_metadata(
                    path=temp_file_path,
                    delimiter=None,
                    # delimiter=delimiter
                )

                # Создаем запрос на импорт
                request = ImportCsvRequest(
                    path=temp_file_path,
                    metadata=metadata
                )

                # Выполняем импорт
                response = self.collection.import_csv(request)
            finally:
                # Удаляем временный файл
                os.unlink(temp_file_path)

            # Формируем результат
            result.success = True
            result.message = _("Import completed successfully")

            result.imported_count = int(response.log.NEW_FIELD_NUMBER)
            result.updated_count = int(response.log.UPDATED_FIELD_NUMBER)
            # result.skipped_count = response.log.NUM
            result.skipped_count = 0  # TODO вычистить/исправить - сейчас не работает корректно
            # result.error_count = response.log.duplicates
            result.error_count = 0

            # Добавляем теги к импортированным карточкам
            if options.tags:
                self._add_tags_to_imported_cards(options.tags, response.log.new)
            
        except Exception as e:
            result.success = False
            result.message = _("Import error: {error}").format(error=str(e))
            if result.errors is None:
                result.errors = []
            result.errors.append(str(e))
            logger.exception('exception', exc_info=e)
        
        return result
    
    def preview_import(self, file_path: str, options: ImportOptions, content: Optional[str] = None, max_preview_lines: Optional[int] = None) -> Tuple[List[str], ValidationResult]:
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
            preview_lines = read_csv_preview(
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
                if max_preview_lines:
                    lines = lines[:max_preview_lines]
                for i, line in enumerate(lines):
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
                from anki.notes import NoteId
                note = self.collection.get_note(NoteId(note_id))
                for tag in tags:
                    note.add_tag(tag)
                self.collection.update_note(note)
        except Exception as e:
            # Логируем ошибку, но не прерываем импорт
            print(f"Ошибка при добавлении тегов: {e}")


def get_clipboard() -> Optional[str]:
    """
    Импортирует данные из буфера обмена и проверяет, что это корректные CSV-данные.
    
    Returns:
        Кортеж (успех, данные или сообщение об ошибке)
    """
    logger.debug("Начало выполнения функции get_clipboard")
    try:
        # Получаем доступ к буферу обмена
        logger.debug("Попытка получить доступ к буферу обмена")
        clipboard = QApplication.clipboard()
        if clipboard is None:
            logger.error("Не удалось получить доступ к буферу обмена")
            return None
        
        logger.debug("Доступ к буферу обмена получен, получение текста")
        # Получаем текст из буфера обмена
        clipboard_text = clipboard.text()
        if not clipboard_text or not clipboard_text.strip():
            logger.warning("Буфер обмена пуст или содержит только пробельные символы")
            return None
        
        logger.debug(f"Получен текст из буфера обмена, длина: {len(clipboard_text)} символов")
        logger.debug(f"Первые 100 символов из буфера обмена: {clipboard_text[:100]}")
        
        # Проверяем, что это корректные CSV-данные
        logger.debug("Валидация содержимого буфера обмена как CSV")
        validator = CSVValidator()
        validation_result = validator.validate_content(clipboard_text)
        
        if not validation_result.is_valid:
            error_message = "Данные в буфере обмена не являются корректными CSV-данными"
            if validation_result.errors:
                error_message += f": {validation_result.errors[0]}"
            logger.error(f"Ошибка валидации: {error_message}")
            logger.debug(f"Ошибки валидации: {validation_result.errors}")
            return None
        
        logger.debug("Валидация содержимого буфера обмена пройдена успешно")
        # Если все проверки пройдены, возвращаем данные
        return clipboard_text
        
    except Exception as e:
        logger.exception(f"Исключение при получении данных из буфера обмена: {e}", exc_info=True)
        logger.error(f"Ошибка при импорте из буфера обмена: {e}")
        return None