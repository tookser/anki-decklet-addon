# """
# Module for managing the settings of the "CSV Stack Manager" addon.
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
#     Settings validation error.
#     """
#     field: str
#     message: str
#
#
# class SettingsValidator:
#     """
#     Class for validating the addon settings.
#     """
#
#     def __init__(self):
#         """Initialize the validator."""
#         self.logger = get_logger("settings_validator")
#
#     def validate(self, settings: AddonSettings, collection: Collection) -> List[SettingsValidationError]:
#         """
#         Validates the settings.
#
#         Args:
#             settings: Settings to validate
#             collection: Anki collection for checking deck existence
#
#         Returns:
#             List of validation errors
#         """
#         errors = []
#
#         # Check the target deck ID
#         if settings.target_deck_id <= 0:
#             errors.append(SettingsValidationError(
#                 field="target_deck_id",
#                 message=_("The deck ID must be a positive number")
#             ))
#         else:
#             # Check whether the deck exists
#             try:
#                 deck = collection.decks.get(DeckId(settings.target_deck_id))
#                 if not deck:
#                     errors.append(SettingsValidationError(
#                         field="target_deck_id",
#                         message=_("Deck with ID {deck_id} does not exist").format(
#                             deck_id=settings.target_deck_id)
#                     ))
#             except Exception as e:
#                 self.logger.error(f"Error while checking whether the deck exists: {e}")
#                 errors.append(SettingsValidationError(
#                     field="target_deck_id",
#                     message=_("Failed to check whether the deck exists")
#                 ))
#
#         # Check the import mode
#         valid_modes = ["append", "update", "replace"]
#         if settings.default_import_mode not in valid_modes:
#             errors.append(SettingsValidationError(
#                 field="default_import_mode",
#                 message=_("Invalid import mode. Valid values: {values}").format(
#                     values=', '.join(valid_modes))
#             ))
#
#         # Check the number of preview lines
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
#     Class for migrating settings between versions.
#     """
#
#     CURRENT_VERSION = 1
#
#     def __init__(self):
#         """Initialize the migrator."""
#         self.logger = get_logger("settings_migrator")
#
#     def migrate(self, settings_data: Dict[str, Any], from_version: Optional[int] = None) -> Dict[str, Any]:
#         """
#         Migrates settings to the current version.
#
#         Args:
#             settings_data: Settings data
#             from_version: Version to migrate from
#
#         Returns:
#             Updated settings data
#         """
#         if from_version is None:
#             # Try to detect the version from the data structure
#             from_version = self._detect_version(settings_data)
#
#         # Perform migrations in order
#         for version in range(from_version, self.CURRENT_VERSION):
#             self.logger.info(f"Migrating from version {version} to {version + 1}")
#             settings_data = self._migrate_to_version(settings_data, version + 1)
#
#         # Add version information
#         settings_data["version"] = self.CURRENT_VERSION
#
#         return settings_data
#
#     def _detect_version(self, settings_data: Dict[str, Any]) -> int:
#         """
#         Detects the settings version from its structure.
#
#         Args:
#             settings_data: Settings data
#
#         Returns:
#             Settings version
#         """
#         # If the version is specified explicitly
#         if "version" in settings_data:
#             return settings_data["version"]
#
#         # Version 0: no auto_backup field
#         if "auto_backup" not in settings_data:
#             return 0
#
#         # Version 1: all fields present
#         return 1
#
#     def _migrate_to_version(self, settings_data: Dict[str, Any], to_version: int) -> Dict[str, Any]:
#         """
#         Migrates to the specified version.
#
#         Args:
#             settings_data: Settings data
#             to_version: Version to migrate to
#
#         Returns:
#             Updated settings data
#         """
#         if to_version == 1:
#             # Migration from version 0 to 1: add the auto_backup field
#             if "auto_backup" not in settings_data:
#                 settings_data["auto_backup"] = True
#
#         return settings_data
#
#
# class SettingsManager:
#     """
#     Class for managing the addon settings.
#     """
#     def __init__(self, collection: Collection):
#         """
#         Initialize the settings manager.
#
#         Args:
#             collection: Anki collection
#         """
#         self.collection = collection
#         self.config_key = "csv_stack_manager"
#         self.logger = get_logger("settings_manager")
#         self.validator = SettingsValidator()
#         self.migrator = SettingsMigrator()
#
#         # Load settings on initialization
#         self._settings = self.load_settings()
#
#     @property
#     def settings(self) -> AddonSettings:
#         """
#         Returns the current settings.
#
#         Returns:
#             Current settings
#         """
#         return self._settings
#
#     def load_settings(self) -> AddonSettings:
#         """
#         Loads settings from the Anki configuration.
#
#         Returns:
#             Loaded settings or default settings
#         """
#         try:
#             config = self.collection.get_config(self.config_key, {})
#             settings_data = config.get("settings", {})
#
#             # Perform settings migration
#             from_version = settings_data.get("version")
#             settings_data = self.migrator.migrate(settings_data, from_version)
#
#             # Save the updated settings (if there was a migration)
#             if from_version != settings_data.get("version"):
#                 config["settings"] = settings_data
#                 self.collection.set_config(self.config_key, config)
#                 self.logger.info(f"Settings migrated from version {from_version} to {settings_data.get('version')}")
#
#             return AddonSettings.from_dict(settings_data)
#         except Exception as e:
#             self.logger.error(f"Error while loading settings: {e}")
#             # Return default settings
#             return self.get_default_settings()
#
#     def save_settings(self, settings: AddonSettings, validate: bool = True) -> bool:
#         """
#         Saves settings to the Anki configuration.
#
#         Args:
#             settings: Settings to save
#             validate: Whether to validate before saving
#
#         Returns:
#             True if the settings were saved successfully
#         """
#         try:
#             # Validate the settings
#             if validate:
#                 errors = self.validator.validate(settings, self.collection)
#                 if errors:
#                     error_messages = [f"{error.field}: {error.message}" for error in errors]
#                     showWarning(_("Errors in settings:") + "\n" + "\n".join(error_messages))
#                     return False
#
#             # Save the settings
#             config = self.collection.get_config(self.config_key, {})
#             settings_data = settings.to_dict()
#             settings_data["version"] = self.migrator.CURRENT_VERSION
#             config["settings"] = settings_data
#             self.collection.set_config(self.config_key, config)
#
#             # Update the internal settings
#             self._settings = settings
#
#             self.logger.info("Settings saved successfully")
#             return True
#         except Exception as e:
#             self.logger.error(f"Error while saving settings: {e}")
#             showWarning(_("Failed to save settings: {error}").format(error=e))
#             return False
#
#     def get_default_settings(self) -> AddonSettings:
#         """
#         Returns the default settings.
#
#         Returns:
#             Default settings
#         """
#         # Try to find the first deck as the default target
#         default_deck_id = 1
#         try:
#             decks = self.collection.decks.all_names_and_ids()
#             if decks:
#                 default_deck_id = decks[0].id
#         except Exception as e:
#             self.logger.error(f"Error while getting the deck list for default settings: {e}")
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
#         Resets the settings to default values.
#
#         Returns:
#             True if the settings were reset successfully
#         """
#         default_settings = self.get_default_settings()
#         return self.save_settings(default_settings, validate=False)
#
#     def get_deck_list(self) -> List[Dict[str, Any]]:
#         """
#         Gets the list of all Anki decks.
#
#         Returns:
#             List of decks with their information
#         """
#         decks = []
#         try:
#             for deck in self.collection.decks.all_names_and_ids():
#                 deck_info = {
#                     "id": deck.id,
#                     "name": deck.name
#                 }
#
#                 # Add the number of cards in the deck
#                 try:
#                     from anki.decks import DeckId
#                     note_count = self.collection.decks.card_count(DeckId(deck.id), include_subdecks=True)
#                     deck_info["note_count"] = note_count
#                 except Exception:
#                     deck_info["note_count"] = 0
#
#                 decks.append(deck_info)
#         except Exception as e:
#             self.logger.error(f"Error while getting the deck list: {e}")
#
#         return decks
#
#     def validate_current_settings(self) -> List[SettingsValidationError]:
#         """
#         Validates the current settings.
#
#         Returns:
#             List of validation errors
#         """
#         return self.validator.validate(self._settings, self.collection)
#
#     def get_deck_name(self, deck_id: int) -> Optional[str]:
#         """
#         Gets the deck name by its ID.
#
#         Args:
#             deck_id: Deck ID
#
#         Returns:
#             Deck name or None if the deck is not found
#         """
#         try:
#             deck = self.collection.decks.decks
#             if deck_id in deck:
#                 deck_info = deck[deck_id]
#             else:
#                 return None
#             return deck_info["name"] if deck_info else None
#         except Exception as e:
#             self.logger.error(f"Error while getting the name of deck {deck_id}: {e}")
#             return None
#
#     def update_setting(self, field: str, value: Any) -> bool:
#         """
#         Updates a single settings field.
#
#         Args:
#             field: Field name
#             value: New value
#
#         Returns:
#             True if the field was updated successfully
#         """
#         if not hasattr(self._settings, field):
#             self.logger.error(f"Unknown settings field: {field}")
#             return False
#
#         try:
#             # Create a copy of the settings and update the field
#             settings_dict = self._settings.to_dict()
#             settings_dict[field] = value
#
#             # Create a new settings object
#             updated_settings = AddonSettings.from_dict(settings_dict)
#
#             # Save the updated settings
#             return self.save_settings(updated_settings)
#         except Exception as e:
#             self.logger.error(f"Error while updating the field {field}: {e}")
#             return False
#
#     def export_settings(self) -> Dict[str, Any]:
#         """
#         Exports the settings to a dictionary.
#
#         Returns:
#             Dictionary with the settings
#         """
#         settings_dict = self._settings.to_dict()
#         settings_dict["version"] = self.migrator.CURRENT_VERSION
#         return settings_dict
#
#     def import_settings(self, settings_dict: Dict[str, Any], validate: bool = True) -> bool:
#         """
#         Imports the settings from a dictionary.
#
#         Args:
#             settings_dict: Dictionary with the settings
#             validate: Whether to validate after the import
#
#         Returns:
#             True if the settings were imported successfully
#         """
#         try:
#             # Perform migration of the imported settings
#             from_version = settings_dict.get("version")
#             settings_dict = self.migrator.migrate(settings_dict, from_version or 0)
#
#             # Create the settings object
#             imported_settings = AddonSettings.from_dict(settings_dict)
#
#             # Save the settings
#             return self.save_settings(imported_settings, validate)
#         except Exception as e:
#             self.logger.error(f"Error while importing settings: {e}")
#             showWarning(_("Failed to import settings: {error}").format(error=e))
#             return False
