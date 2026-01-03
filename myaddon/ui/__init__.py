"""
Модуль пользовательского интерфейса для дополнения Anki.
"""

# Импортируем диалоговые окна
from .dialogs import (
    AddStackDialog,
    SelectStackDialog,
    SettingsDialog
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
    'SelectStackDialog', 
    'SettingsDialog',
    
    # Виджеты
    'StackPreviewWidget',
    'StackListWidget',
    'StackInfoWidget',
    'StackStatsWidget'
]