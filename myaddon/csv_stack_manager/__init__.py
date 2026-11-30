"""
Module for managing CSV stacks for the Anki addon.
"""

# there are a lot of bad/dead/llm code lines here

from .stack_info import StackInfo
from .stack_manager import StackManager
from .stack_repository import StackRepository
from .csv_importer import CSVImporter, ImportOptions, ImportResult, ImportMode
# from .settings_manager import SettingsManager, SettingsValidator, SettingsMigrator, SettingsValidationError

__all__ = [
    "StackInfo",
    "StackManager",
    "StackRepository",
    "CSVImporter",
    "ImportOptions",
    "ImportResult",
    "ImportMode",
]
