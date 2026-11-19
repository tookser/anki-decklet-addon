# """
# Модуль для управления настройками дополнения "Менеджер стопок CSV".
# """
# import logging
# from typing import Dict, List, Optional, Any, Tuple
# from dataclasses import dataclass
#
# from anki.collection import Collection
# from anki.decks import DeckId
# from aqt.utils import showWarning
#
# from localization import _
# from logger_builder.logger_builder import get_logger
#
#
# @dataclass
# class SettingsValidationError:
#     """
#     Ошибка валидации настроек.
#     """
#     field: str
#     message: str
#
#
# class SettingsValidator:
#     """
#     Класс для валидации настроек дополнения.
#     """
#
#     def __init__(self):
#         """Инициализация валидатора."""
#         self.logger = get_logger("settings_validator")
#
#     def validate(self, settings: AddonSettings, collection: Collection) -> List[SettingsValidationError]:
#         """
#         Валидирует настройки.
#
#         Args:
#             settings: Настройки для валидации
#             collection: Коллекция Anki для проверки существования колод
#
#         Returns:
#             Список ошибок валидации
#         """
#         errors = []
#
#         # Проверка ID целевой колоды
#         if settings.target_deck_id <= 0:
#             errors.append(SettingsValidationError(
#                 field="target_deck_id",
#                 message=_("The deck ID must be a positive number")
#             ))
#         else:
#             # Проверяем, существует ли колода
#             try:
#                 deck = collection.decks.get(DeckId(settings.target_deck_id))
#                 if not deck:
#                     errors.append(SettingsValidationError(
#                         field="target_deck_id",
#                         message=_("Deck with ID {deck_id} does not exist").format(
#                             deck_id=settings.target_deck_id)
#                     ))
#             except Exception as e:
#                 self.logger.error(f"Ошибка при проверке существования колоды: {e}")
#                 errors.append(SettingsValidationError(
#                     field="target_deck_id",
#                     message=_("Failed to check whether the deck exists")
#                 ))
#
#         # Проверка режима импорта
#         valid_modes = ["append", "update", "replace"]
#         if settings.default_import_mode not in valid_modes:
#             errors.append(SettingsValidationError(
#                 field="default_import_mode",
#                 message=_("Invalid import mode. Valid values: {values}").format(
#                     values=', '.join(valid_modes))
#             ))
#
#         # Проверка количества строк для предпросмотра
#         if settings.preview_lines is not None and settings.preview_lines <= 0:
#             errors.append(SettingsValidationError(
#                 field="preview_lines",
#                 message=_("The number of preview lines must be a positive number")
#             ))
#         elif settings.preview_lines is not None and settings.preview_lines > 50:
#             errors.append(SettingsValidationError(
#                 field="preview_lines",
#                 message=_("The number of preview lines must not exceed 50")
#             ))
#
#         return errors
#
#
# class SettingsMigrator:
#     """
#     Класс для миграции настроек между версиями.
#     """
#
#     CURRENT_VERSION = 1
#
#     def __init__(self):
#         """Инициализация мигратора."""
#         self.logger = get_logger("settings_migrator")
#
#     def migrate(self, settings_data: Dict[str, Any], from_version: Optional[int] = None) -> Dict[str, Any]:
#         """
#         Выполняет миграцию настроек до текущей версии.
#
#         Args:
#             settings_data: Данные настроек
#             from_version: Версия, из которой выполняется миграция
#
#         Returns:
#             Обновленные данные настроек
#         """
#         if from_version is None:
#             # Пытаемся определить версию по структуре данных
#             from_version = self._detect_version(settings_data)
#
#         # Выполняем миграции по порядку
#         for version in range(from_version, self.CURRENT_VERSION):
#             self.logger.info(f"Выполняем миграцию с версии {version} на {version + 1}")
#             settings_data = self._migrate_to_version(settings_data, version + 1)
#
#         # Добавляем информацию о версии
#         settings_data["version"] = self.CURRENT_VERSION
#
#         return settings_data
#
#     def _detect_version(self, settings_data: Dict[str, Any]) -> int:
#         """
#         Определяет версию настроек по их структуре.
#
#         Args:
#             settings_data: Данные настроек
#
#         Returns:
#             Версия настроек
#         """
#         # Если версия указана явно
#         if "version" in settings_data:
#             return settings_data["version"]
#
#         # Версия 0: нет поля auto_backup
#         if "auto_backup" not in settings_data:
#             return 0
#
#         # Версия 1: все поля присутствуют
#         return 1
#
#     def _migrate_to_version(self, settings_data: Dict[str, Any], to_version: int) -> Dict[str, Any]:
#         """
#         Выполняет миграцию до указанной версии.
#
#         Args:
#             settings_data: Данные настроек
#             to_version: Версия, до которой выполняется миграция
#
#         Returns:
#             Обновленные данные настроек
#         """
#         if to_version == 1:
#             # Миграция с версии 0 на 1: добавляем поле auto_backup
#             if "auto_backup" not in settings_data:
#                 settings_data["auto_backup"] = True
#
#         return settings_data
#
#
# class SettingsManager:
#     """
#     Класс для управления настройками дополнения.
#     """
#     def __init__(self, collection: Collection):
#         """
#         Инициализация менеджера настроек.
#
#         Args:
#             collection: Коллекция Anki
#         """
#         self.collection = collection
#         self.config_key = "csv_stack_manager"
#         self.logger = get_logger("settings_manager")
#         self.validator = SettingsValidator()
#         self.migrator = SettingsMigrator()
#
#         # Загружаем настройки при инициализации
#         self._settings = self.load_settings()
#
#     @property
#     def settings(self) -> AddonSettings:
#         """
#         Возвращает текущие настройки.
#
#         Returns:
#             Текущие настройки
#         """
#         return self._settings
#
#     def load_settings(self) -> AddonSettings:
#         """
#         Загружает настройки из конфигурации Anki.
#
#         Returns:
#             Загруженные настройки или настройки по умолчанию
#         """
#         try:
#             config = self.collection.get_config(self.config_key, {})
#             settings_data = config.get("settings", {})
#
#             # Выполняем миграцию настроек
#             from_version = settings_data.get("version")
#             settings_data = self.migrator.migrate(settings_data, from_version)
#
#             # Сохраняем обновленные настройки (если была миграция)
#             if from_version != settings_data.get("version"):
#                 config["settings"] = settings_data
#                 self.collection.set_config(self.config_key, config)
#                 self.logger.info(f"Настройки мигрированы с версии {from_version} на {settings_data.get('version')}")
#
#             return AddonSettings.from_dict(settings_data)
#         except Exception as e:
#             self.logger.error(f"Ошибка при загрузке настроек: {e}")
#             # Возвращаем настройки по умолчанию
#             return self.get_default_settings()
#
#     def save_settings(self, settings: AddonSettings, validate: bool = True) -> bool:
#         """
#         Сохраняет настройки в конфигурацию Anki.
#
#         Args:
#             settings: Настройки для сохранения
#             validate: Выполнять ли валидацию перед сохранением
#
#         Returns:
#             True если настройки успешно сохранены
#         """
#         try:
#             # Валидация настроек
#             if validate:
#                 errors = self.validator.validate(settings, self.collection)
#                 if errors:
#                     error_messages = [f"{error.field}: {error.message}" for error in errors]
#                     showWarning(_("Errors in settings:") + "\n" + "\n".join(error_messages))
#                     return False
#
#             # Сохраняем настройки
#             config = self.collection.get_config(self.config_key, {})
#             settings_data = settings.to_dict()
#             settings_data["version"] = self.migrator.CURRENT_VERSION
#             config["settings"] = settings_data
#             self.collection.set_config(self.config_key, config)
#
#             # Обновляем внутренние настройки
#             self._settings = settings
#
#             self.logger.info("Настройки успешно сохранены")
#             return True
#         except Exception as e:
#             self.logger.error(f"Ошибка при сохранении настроек: {e}")
#             showWarning(_("Failed to save settings: {error}").format(error=e))
#             return False
#
#     def get_default_settings(self) -> AddonSettings:
#         """
#         Возвращает настройки по умолчанию.
#
#         Returns:
#             Настройки по умолчанию
#         """
#         # Пытаемся найти первую колоду в качестве целевой по умолчанию
#         default_deck_id = 1
#         try:
#             decks = self.collection.decks.all_names_and_ids()
#             if decks:
#                 default_deck_id = decks[0].id
#         except Exception as e:
#             self.logger.error(f"Ошибка при получении списка колод для настроек по умолчанию: {e}")
#
#         return AddonSettings(
#             target_deck_id=default_deck_id,
#             default_import_mode="append",
#             preview_lines=5,
#             auto_backup=True
#         )
#
#     def reset_to_defaults(self) -> bool:
#         """
#         Сбрасывает настройки к значениям по умолчанию.
#
#         Returns:
#             True если настройки успешно сброшены
#         """
#         default_settings = self.get_default_settings()
#         return self.save_settings(default_settings, validate=False)
#
#     def get_deck_list(self) -> List[Dict[str, Any]]:
#         """
#         Получает список всех колод Anki.
#
#         Returns:
#             Список колод с информацией о них
#         """
#         decks = []
#         try:
#             for deck in self.collection.decks.all_names_and_ids():
#                 deck_info = {
#                     "id": deck.id,
#                     "name": deck.name
#                 }
#
#                 # Добавляем количество карточек в колоде
#                 try:
#                     from anki.decks import DeckId
#                     note_count = self.collection.decks.card_count(DeckId(deck.id), include_subdecks=True)
#                     deck_info["note_count"] = note_count
#                 except Exception:
#                     deck_info["note_count"] = 0
#
#                 decks.append(deck_info)
#         except Exception as e:
#             self.logger.error(f"Ошибка при получении списка колод: {e}")
#
#         return decks
#
#     def validate_current_settings(self) -> List[SettingsValidationError]:
#         """
#         Валидирует текущие настройки.
#
#         Returns:
#             Список ошибок валидации
#         """
#         return self.validator.validate(self._settings, self.collection)
#
#     def get_deck_name(self, deck_id: int) -> Optional[str]:
#         """
#         Получает название колоды по её ID.
#
#         Args:
#             deck_id: ID колоды
#
#         Returns:
#             Название колоды или None если колода не найдена
#         """
#         try:
#             deck = self.collection.decks.decks
#             if deck_id in deck:
#                 deck_info = deck[deck_id]
#             else:
#                 return None
#             return deck_info["name"] if deck_info else None
#         except Exception as e:
#             self.logger.error(f"Ошибка при получении названия колоды {deck_id}: {e}")
#             return None
#
#     def update_setting(self, field: str, value: Any) -> bool:
#         """
#         Обновляет одно поле в настройках.
#
#         Args:
#             field: Имя поля
#             value: Новое значение
#
#         Returns:
#             True если поле успешно обновлено
#         """
#         if not hasattr(self._settings, field):
#             self.logger.error(f"Неизвестное поле настроек: {field}")
#             return False
#
#         try:
#             # Создаем копию настроек и обновляем поле
#             settings_dict = self._settings.to_dict()
#             settings_dict[field] = value
#
#             # Создаем новый объект настроек
#             updated_settings = AddonSettings.from_dict(settings_dict)
#
#             # Сохраняем обновленные настройки
#             return self.save_settings(updated_settings)
#         except Exception as e:
#             self.logger.error(f"Ошибка при обновлении поля {field}: {e}")
#             return False
#
#     def export_settings(self) -> Dict[str, Any]:
#         """
#         Экспортирует настройки в словарь.
#
#         Returns:
#             Словарь с настройками
#         """
#         settings_dict = self._settings.to_dict()
#         settings_dict["version"] = self.migrator.CURRENT_VERSION
#         return settings_dict
#
#     def import_settings(self, settings_dict: Dict[str, Any], validate: bool = True) -> bool:
#         """
#         Импортирует настройки из словаря.
#
#         Args:
#             settings_dict: Словарь с настройками
#             validate: Выполнять ли валидацию после импорта
#
#         Returns:
#             True если настройки успешно импортированы
#         """
#         try:
#             # Выполняем миграцию импортируемых настроек
#             from_version = settings_dict.get("version")
#             settings_dict = self.migrator.migrate(settings_dict, from_version or 0)
#
#             # Создаем объект настроек
#             imported_settings = AddonSettings.from_dict(settings_dict)
#
#             # Сохраняем настройки
#             return self.save_settings(imported_settings, validate)
#         except Exception as e:
#             self.logger.error(f"Ошибка при импорте настроек: {e}")
#             showWarning(_("Failed to import settings: {error}").format(error=e))
#             return False