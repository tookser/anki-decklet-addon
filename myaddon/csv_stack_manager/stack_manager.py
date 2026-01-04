"""
Менеджер стопок CSV для дополнения Anki.
"""
import os
from typing import List, Optional, Dict, Any
from csv_stack_manager.models import StackInfo, AddonSettings
from utils.file_utils import read_csv_preview, count_csv_rows, validate_csv_file, detect_encoding
from csv_stack_manager.csv_importer import CSVImporter, ImportOptions, ImportResult, ImportMode
from csv_stack_manager.settings_manager import SettingsManager


class StackStorage:
    """
    Класс для сохранения и загрузки данных стопок в конфигурацию Anki.
    """
    
    def __init__(self, collection):
        """
        Инициализация хранилища.
        
        Args:
            collection: Коллекция Anki для сохранения настроек
        """
        self.collection = collection
        self.config_key = "csv_stack_manager"
    
    def save_stacks(self, stacks: List[StackInfo]) -> None:
        """
        Сохраняет список стопок в конфигурацию.
        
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
        config = self.collection.get_config(self.config_key, {})
        stacks_data = config.get("stacks", [])
        return [StackInfo.from_dict(stack_data) for stack_data in stacks_data]


class StackManager:
    """
    Класс для управления стопками CSV.
    """
    
    def __init__(self, collection):
        """
        Инициализация менеджера стопок.
        
        Args:
            collection: Коллекция Anki
        """
        self.collection = collection
        self.storage = StackStorage(collection)
        self.settings_manager = SettingsManager(collection)
        self._stacks = self.storage.load_stacks()
    
    @property
    def stacks(self) -> List[StackInfo]:
        """
        Возвращает список всех стопок.
        
        Returns:
            Список стопок
        """
        return self._stacks
    
    @property
    def settings(self) -> AddonSettings:
        """
        Возвращает настройки дополнения.
        
        Returns:
            Настройки дополнения
        """
        return self.settings_manager.settings
    
    def update_settings(self, settings: AddonSettings) -> bool:
        """
        Обновляет настройки дополнения.
        
        Args:
            settings: Новые настройки
            
        Returns:
            True если настройки успешно обновлены
        """
        return self.settings_manager.save_settings(settings)
    
    def get_deck_list(self) -> List[Dict[str, Any]]:
        """
        Получает список всех колод Anki.
        
        Returns:
            Список колод с информацией о них
        """
        return self.settings_manager.get_deck_list()
    
    def get_deck_name(self, deck_id: int) -> Optional[str]:
        """
        Получает название колоды по её ID.
        
        Args:
            deck_id: ID колоды
            
        Returns:
            Название колоды или None если колода не найдена
        """
        return self.settings_manager.get_deck_name(deck_id)
    
    def add_stack(self, name: str, file_path: str) -> StackInfo:
        """
        Добавляет новую стопку.
        
        Args:
            name: Название стопки
            file_path: Путь к файлу
            
        Returns:
            Созданная стопка
            
        Raises:
            FileNotFoundError: Если файл не найден
            ValueError: Если файл не является валидным CSV
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        
        # Проверка, что это CSV файл
        if not file_path.lower().endswith('.csv'):
            raise ValueError("Файл должен иметь расширение .csv")
        
        # Валидация файла
        is_valid, error_message = validate_csv_file(file_path)
        if not is_valid:
            raise ValueError(f"Файл не является валидным CSV: {error_message}")
        
        # Создание предпросмотра и подсчет карточек
        preview_lines, _, _ = read_csv_preview(file_path, max_lines=self.settings.preview_lines)
        preview = "\n".join(preview_lines)
        card_count = count_csv_rows(file_path)
        
        # Чтение полного содержимого файла
        encoding = detect_encoding(file_path)
        content = ""
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                content = file.read()
        except Exception as e:
            raise ValueError(f"Не удалось прочитать содержимое файла: {e}")
        
        # Создание новой стопки
        stack = StackInfo(
            name=name,
            file_path=file_path,
            preview=preview,
            content=content,
            card_count=card_count
        )
        
        # Добавление в список и сохранение
        self._stacks.append(stack)
        self.storage.save_stacks(self._stacks)
        
        return stack
    
    def remove_stack(self, stack_id: str) -> bool:
        """
        Удаляет стопку по ID.
        
        Args:
            stack_id: ID стопки для удаления
            
        Returns:
            True если стопка была удалена, False если стопка не найдена
        """
        for i, stack in enumerate(self._stacks):
            if stack.id == stack_id:
                del self._stacks[i]
                self.storage.save_stacks(self._stacks)
                return True
        return False
    
    def get_stack(self, stack_id: str) -> Optional[StackInfo]:
        """
        Возвращает стопку по ID.
        
        Args:
            stack_id: ID стопки
            
        Returns:
            Найденная стопка или None
        """
        for stack in self._stacks:
            if stack.id == stack_id:
                return stack
        return None
    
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
            self.storage.save_stacks(self._stacks)
            return True
        return False
    
    def get_random_stack(self) -> Optional[StackInfo]:
        """
        Возвращает случайную стопку.
        
        Returns:
            Случайная стопка или None если стопок нет
        """
        if not self._stacks:
            return None
        
        import random
        return random.choice(self._stacks)
    
    def refresh_stack_preview(self, stack_id: str) -> bool:
        """
        Обновляет предпросмотр и количество карточек для стопки.
        
        Args:
            stack_id: ID стопки
            
        Returns:
            True если данные были обновлены, False если стопка не найдена
        """
        stack = self.get_stack(stack_id)
        if not stack:
            return False
        
        if not os.path.exists(stack.file_path):
            return False
        
        # Создание предпросмотра и подсчет карточек
        preview_lines, _, _ = read_csv_preview(stack.file_path, max_lines=self.settings.preview_lines)
        preview = "\n".join(preview_lines)
        card_count = count_csv_rows(stack.file_path)
        
        stack.preview = preview
        stack.card_count = card_count
        self.storage.save_stacks(self._stacks)
        
        return True
    
    def import_stack(self, stack_id: str, deck_id: Optional[int] = None, import_mode: ImportMode = ImportMode.APPEND, delete_after_import: bool = False) -> ImportResult:
        """
        Импортирует стопку в указанную колоду.
        
        Args:
            stack_id: ID стопки
            deck_id: ID колоды (если None, используется из настроек)
            import_mode: Режим импорта
            delete_after_import: Удалить стопку после успешного импорта
            
        Returns:
            Результат импорта
        """
        stack = self.get_stack(stack_id)
        if not stack:
            return ImportResult(success=False, message="Стопка не найдена")
        
        # Проверяем наличие содержимого в объекте StackInfo
        if not stack.content:
            # Если содержимого нет, проверяем наличие файла на диске
            if not os.path.exists(stack.file_path):
                return ImportResult(success=False, message="Файл стопки не найден и отсутствует содержимое в хранилище")
            
            # Читаем содержимое из файла
            encoding = detect_encoding(stack.file_path)
            try:
                with open(stack.file_path, 'r', encoding=encoding) as file:
                    content = file.read()
            except Exception as e:
                return ImportResult(success=False, message=f"Не удалось прочитать файл: {e}")
        else:
            # Используем сохранённое содержимое
            content = stack.content
        
        # Используем ID колоды из настроек, если не указан
        if deck_id is None:
            deck_id = self.settings.target_deck_id
        
        # Проверяем существование колоды
        deck_name = self.settings_manager.get_deck_name(deck_id)
        if deck_name is None:
            return ImportResult(
                success=False,
                message=f"Колода с ID {deck_id} не существует или была удалена"
            )
        
        # Создаем импортер и опции
        importer = CSVImporter(self.collection)
        options = ImportOptions(
            deck_id=deck_id,
            import_mode=import_mode
        )
        
        # Импортируем содержимое
        result = importer.import_csv(stack.file_path, options, content=content)
        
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
            encoding = detect_encoding(stack.file_path)
            try:
                with open(stack.file_path, 'r', encoding=encoding) as file:
                    content = file.read()
            except Exception:
                return [], False
        else:
            # Используем сохранённое содержимое
            content = stack.content
        
        # Создаем импортер и опции
        importer = CSVImporter(self.collection)
        options = ImportOptions()
        
        # Получаем предпросмотр
        preview_lines, validation_result = importer.preview_import(stack.file_path, options, content=content)
        
        return preview_lines, validation_result.is_valid