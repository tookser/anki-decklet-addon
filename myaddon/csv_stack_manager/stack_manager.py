"""
stack manager
stack stores in collection (metadata such as name etc.) AND in user_files folder
"""
import datetime
import os
import random
import tempfile
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any

from anki.collection import Collection
from anki.utils import tmpfile
from aqt import mw

from config import Config
from csv_stack_manager.csv_importer import CSVImporter, ImportOptions, ImportResult, ImportMode, \
    get_clipboard
from csv_stack_manager.stack_info import StackInfo
from csv_stack_manager.stack_info_decorated import StackInfoDecorated
from localization import _
from logger_builder.logger_builder import get_logger
from utils.file_utils import count_csv_rows, detect_encoding
from utils.validation import CSVValidator

logger = get_logger("stack_manager")


class StackStorage:
    """
    additional class
    todo eliminate
    """

    def __init__(self, collection):
        """
        Инициализация хранилища.
        
        Args:
            collection: Коллекция Anki для сохранения настроек
        """
        self.collection = collection
        self.config_key = Config().CONFIG_KEY

    def save_stack(self, stack: StackInfo) -> None:
        """
        save stack to the configuration

        Args:
            stacks: Список стопок для сохранения
        """
        stacks_data = [stack.to_dict() for stack in stacks]
        config = self.collection.get_config(self.config_key, {})
        config["stacks"] = stacks_data
        self.collection.set_config(self.config_key, config)

    def load_stacks(self) -> List[StackInfo]:
        """
        Загружает список стопок из конфигурации.
        
        Returns:
            Список загруженных стопок
        """
        # config = self.collection.get_config(self.config_key, {})
        # stacks_data = config.get("stacks", [])
        return [StackInfo.from_dict(stack_data) for stack_data in stacks_data]




class StackRepository:
    """
    Class for stack management (CRUD)
    """

    def __init__(self, collection):
        """
        Инициализация менеджера стопок.
        
        Args:
            collection: Коллекция Anki
        """
        # pass
        self.col = collection
        # self.storage = StackStorage(collection)
        # self._stacks = self.storage.load_stacks()


    def _get_all_meta(self) -> list:
        """load all metadata"""
        return self.col.conf.get(Config().CONFIG_KEY, [])

    def _save_all_meta(self, meta_dict: list) -> None:
        """save all metadata"""
        self.col.conf[Config().CONFIG_KEY] = meta_dict
        self.col.set_modified()

    def _get_filename_by_id(self, id: str) -> str:
        return str(Path(Config().USER_FILES_FOLDER) / (id+'.csv'))

    def _get_content_by_id(self, id: str) -> str:
        """get content by id"""
        try:
            with open(
                    self._get_filename_by_id(id),
                      encoding=Config().INTERNAL_ENCODING) as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise ValueError("no such file")


    def get_list_stacks(self) -> List[StackInfo]:
        """
        Возвращает список всех стопок.
        
        Returns:
            Список стопок
        """
        meta = self._get_all_meta()
        for stck in meta:
            stck['content'] = self._get_content_by_id(stck['id'])
        return [StackInfo.from_dict(stck) for stck in meta]

    def get_stack_by_id(self, id: str) -> Optional[StackInfo]:
        """
        get stack info

        Args:
            id:

        Returns: StackInfo or None
        """
        stacks = self.get_list_stacks()
        for stck in stacks:
            if stck.id == id:
                return stck
        else:
            return None

    def add_stack(self, stack: StackInfo):
        """
        save new stack

        Args:
            stack: stackinfo
        """
        if self.get_stack_by_id(stack.id) is not None:
            raise ValueError('duplicated ids')
        data = self._get_all_meta()
        data.append(stack.to_dict_without_content())

        with open(self._get_filename_by_id(stack.id),
                  "w",
                  encoding=Config().INTERNAL_ENCODING) as f:
            f.write(stack.content)

    def remove_stack(self, stack_id: str) -> bool:
        """
        remove stack by id

        Args:
            stack_id: stack id

        Returns:
            True if deleted, False if not found
        """
        meta = self._get_all_meta()
        for i, stack in enumerate(meta):
            if stack['id'] == stack_id:
                del meta[i]
                os.remove(self._get_filename_by_id(stack_id))
                self._save_all_meta(meta)
                return True
        return False

    def _get_stack_position(self, id: str) -> Optional[int]:
        stacks = self.get_list_stacks()
        for i in range(len(stacks)):
            if stacks[i].id == id:
                return i
        else:
            return None

    def update_stack(self, stack):
        stack_existed = self.get_stack_by_id(stack.id)
        if stack_existed is None:
            raise ValueError("stack with this id doesn't exist")

        stack_position = self._get_stack_position(stack.id)
        if stack_position is None:
            raise ValueError("Strange error")

        meta = self._get_all_meta()
        meta[stack_position] = stack.to_dict_without_content()
        self._save_all_meta(meta)

        with open(self._get_filename_by_id(stack.id),
                  "w",
                  encoding=Config().INTERNAL_ENCODING) as f:
            f.write(stack.content)


class StackManager:
    def __init__(self, col: Collection, repository: StackRepository):
        self.col = col
        self.repository = repository

    def add_stack(self, name: str, file_path: str) -> StackInfoDecorated:
        """
        Add stack from file

        Args:
            name: Название стопки
            file_path: Путь к файлу

        Returns:
            Added deck with info about adding

        Raises:
            FileNotFoundError: file not found
            ValueError: file is not valid csv
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(_("File not found: {path}").format(path=file_path))

        # Проверка, что это CSV файл
        if not file_path.lower().endswith('.csv'):
            raise ValueError(_("The file must have the .csv extension"))

        # Валидация файла
        result = CSVValidator().validate_file(file_path)
        if not result.is_valid:
            reason = result.errors[0] if result.errors else ""
            raise ValueError(_("The file is not a valid CSV: {reason}").format(reason=reason))

        # Чтение полного содержимого файла
        try:
            with open(file_path, 'rb') as file:
                raw = file.read()
            content = raw.decode(result.encoding)
        except Exception as e:
            raise ValueError(_("Failed to read the file contents: {error}").format(error=e))

        # Создание новой стопки
        stack = StackInfo(
            id=str(uuid.uuid4()),
            name=name,
            file_path=file_path,
            content=content,
            card_count=result.row_count,
            added_date=datetime.datetime.now().isoformat(),
            added_date_date=datetime.datetime.now(),
        )

        self.repository.add_stack(stack)

        return StackInfoDecorated(stack, result.warnings)

    def add_stack_from_text(self, name: str, text: str) -> StackInfoDecorated:
        """
        Добавляет стопку по тексту
        """

        temp_file_name: str = tmpfile(suffix='stacklet_from_text.csv')
        with open(temp_file_name, 'w', encoding=Config().INTERNAL_ENCODING) as file:
            file.write(text)
        return self.add_stack(name, temp_file_name)


    def get_stack(self, stack_id: str) -> Optional[StackInfo]:
        """
        Возвращает стопку по ID.
        TODO remove
        
        Args:
            stack_id: ID стопки
            
        Returns:
            Найденная стопка или None
        """
        return self.repository.get_stack_by_id(stack_id)

    def update_stack_usage(self, stack_id: str) -> bool:
        """
        Обновляет дату последнего использования стопки.
        
        Args:
            stack_id: ID стопки
            
        Returns:
            True если дата была обновлена, False если стопка не найдена
        """
        stack = self.get_stack(stack_id)
        if stack:
            stack.update_last_used()
            self.repository.update_stack(stack)
            return True
        return False

    def get_random_stack(self) -> Optional[StackInfo]:
        """
        Возвращает случайную стопку.
        
        Returns:
            Случайная стопка или None если стопок нет
        """
        if not self.repository.get_list_stacks():
            return None

        return random.choice(self.repository.get_list_stacks())

    # def refresh_stack_preview(self, stack_id: str) -> bool:
    #     """
    #     Обновляет предпросмотр и количество карточек для стопки.
    #
    #     Args:
    #         stack_id: ID стопки
    #
    #     Returns:
    #         True если данные были обновлены, False если стопка не найдена
    #     """
    #     stack = self.get_stack(stack_id)
    #     if not stack:
    #         return False
    #
    #     if not os.path.exists(stack.file_path):
    #         return False
    #
    #     # Создание предпросмотра и подсчет карточек
    #     # preview_lines, _, _ = read_csv_preview(stack.file_path, max_lines=self.settings.preview_lines)
    #
    #     card_count = count_csv_rows(stack.file_path)
    #
    #     stack.card_count = card_count
    #     self.storage.save_stacks(self._stacks)
    #
    #     return True

    def import_stack(self, stack_id: str, deck_id: int, import_mode: ImportMode = ImportMode.APPEND,
                     delete_after_import: bool = False) -> ImportResult:
        """
        Импортирует стопку в указанную колоду.
        
        Args:
            stack_id: ID стопки
            deck_id: ID колоды
            import_mode: Режим импорта
            delete_after_import: Удалить стопку после успешного импорта
            
        Returns:
            Результат импорта
        """
        raise NotImplementedError("not implemented yet")
        stack = self.get_stack(stack_id)
        if not stack:
            return ImportResult(success=False, message=_("Stack not found"))

        # Проверяем наличие содержимого в объекте StackInfo
        content = stack.content

        # if deck_id is None:
        #     # deck_id = self.settings.target_deck_id
        #     return ImportResult(
        #         success=False,
        #         message=_("No deck ID provided")
        #     )

        # Проверяем существование колоды
        deck_name = self.settings_manager.get_deck_name(deck_id)
        if deck_name is None:
            return ImportResult(
                success=False,
                message=_("Deck with ID {deck_id} does not exist or has been deleted").format(deck_id=deck_id)
            )

        # Создаем импортер и опции
        importer = CSVImporter(self.col)
        options = ImportOptions(
            deck_id=deck_id,
            import_mode=import_mode
        )

        # Импортируем содержимое
        result = importer.import_csv(options, content=content)

        # Обновляем дату последнего использования
        if result.success:
            self.update_stack_usage(stack_id)

            # Удаляем стопку после успешного импорта, если указано
            if delete_after_import:
                self.remove_stack(stack_id)

        return result

    def preview_import(self, stack_id: str) -> tuple[List[str], bool]:
        """
        Создает предпросмотр импорта для стопки.
        
        Args:
            stack_id: ID стопки
            
        Returns:
            Кортеж (строки предпросмотра, успешна ли валидация)
        """
        stack = self.get_stack(stack_id)
        if not stack:
            return [], False

        # Проверяем наличие содержимого в объекте StackInfo
        if not stack.content:
            # Если содержимого нет, проверяем наличие файла на диске
            if not os.path.exists(stack.file_path):
                return [], False

            # Читаем содержимое из файла
            encoding = detect_encoding(stack.file_path) or 'utf-8'
            try:
                with open(stack.file_path, 'r', encoding=encoding) as file:
                    content = file.read()
            except Exception:
                return [], False
        else:
            # Используем сохранённое содержимое
            content = stack.content

        # Создаем импортер и опции
        importer = CSVImporter(self.col)
        options = ImportOptions()

        # Получаем предпросмотр
        preview_lines, validation_result = importer.preview_import(stack.file_path, options, content=content)

        return preview_lines, validation_result.is_valid

    def add_stack_from_clipboard(self) -> StackInfoDecorated:
        """
        Добавляет новую стопку из содержимого буфера обмена.

        Returns:
            Созданная стопка

        Raises:
            ValueError: Если в буфере обмена некорректные данные или произошла ошибка
        """
        logger.debug("Начало выполнения функции add_stack_from_clipboard")

        logger.debug("Получение данных из буфера обмена")
        clipboard_content = get_clipboard()

        if clipboard_content is None:
            logger.error("Не удалось получить данные из буфера обмена")
            raise ValueError(_("Unknown error during import from the clipboard"))

        logger.debug(f"Получено содержимое из буфера обмена, длина: {len(clipboard_content)} символов")
        logger.debug(f"Первые 100 символов из буфера обмена: {clipboard_content[:100]}")

        temp_file_path = ""
        try:
            logger.debug("Создание временного файла для содержимого буфера обмена")
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
                temp_file.write(clipboard_content)
                temp_file_path = temp_file.name
            logger.debug(f"Временный файл создан: {temp_file_path}")

            logger.debug("Добавление стопки из временного файла")
            stack_info_decorated = self.add_stack(_("(stack from clipboard)"), temp_file_path)
            logger.debug(
                f"Создана стопка: name={stack_info_decorated.stack_info.name}, id={stack_info_decorated.stack_info.id}, card_count={stack_info_decorated.stack_info.card_count}")
            return stack_info_decorated
        finally:
            if temp_file_path and os.path.exists(temp_file_path):
                os.remove(temp_file_path)
