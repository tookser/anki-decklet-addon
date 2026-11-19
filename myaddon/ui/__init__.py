"""
Модуль пользовательского интерфейса для дополнения Anki.
"""

# Импортируем диалоговые окна
from .dialogs import (
    AddStackDialog,
    ImportStackDialog,
    AddStackFromTextEditDialog
)
from .settings_dialog import SettingsDialog

# Импортируем виджеты
from .widgets import (
    # StackPreviewWidget,
    StackListWidget,
    DefaultLabel,
    # StackInfoWidget,
    StackStatsWidget
)

__all__ = [
    # Диалоговые окна
    'AddStackDialog',
    'AddStackFromTextEditDialog',
    'ImportStackDialog',
    'SettingsDialog',
    
    # Виджеты
    # 'StackPreviewWidget',
    'StackListWidget',
    # 'StackInfoWidget',
    'DefaultLabel',
    'StackStatsWidget',
]