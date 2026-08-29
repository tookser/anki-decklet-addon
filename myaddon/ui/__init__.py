"""
Модуль пользовательского интерфейса для дополнения Anki.
"""

# Импортируем диалоговые окна
from .dialogs import (
    AddStackDialog,
    SelectStackDialog,
    SettingsDialog, AddStackFromTextEditDialog
)

# Импортируем виджеты
from .widgets import (
    StackPreviewWidget,
    StackListWidget,
    StackInfoWidget,
    StackStatsWidget
)

__all__ = [
    # Диалоговые окна
    'AddStackDialog',
    'AddStackFromTextEditDialog',
    'SelectStackDialog', 
    'SettingsDialog',
    
    # Виджеты
    'StackPreviewWidget',
    'StackListWidget',
    'StackInfoWidget',
    'StackStatsWidget'
]