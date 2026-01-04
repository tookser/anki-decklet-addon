"""
Модели данных для менеджера стопок CSV.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
import uuid

from aqt import mw

from csv_stack_manager import SettingsManager


@dataclass
class StackInfo:
    """
    Информация о стопке CSV-файлов с карточками.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    file_path: str = ""
    content: str = ""  # Полное содержимое CSV-файла
    added_date: str = field(default_factory=lambda: datetime.now().isoformat())
    last_used: Optional[str] = None
    card_count: int = 0
    
    def update_last_used(self) -> None:
        """Обновляет дату последнего использования."""
        self.last_used = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект в словарь для сохранения."""
        return {
            "id": self.id,
            "name": self.name,
            "file_path": self.file_path,
            "preview": self.preview,
            "content": self.content,
            "added_date": self.added_date,
            "last_used": self.last_used,
            "card_count": self.card_count
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StackInfo":
        """Создает объект из словаря."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            file_path=data.get("file_path", ""),
            content=data.get("content", ""),
            added_date=data.get("added_date", datetime.now().isoformat()),
            last_used=data.get("last_used"),
            card_count=data.get("card_count", 0)
        )

    @property
    def preview(self) -> str:
        settings = SettingsManager(collection=mw.col)
        if settings.settings.preview_lines is not None:
            return '\n'.join(self.content.split('\n')[:settings.settings.preview_lines])
        else:
            return self.content


@dataclass
class AddonSettings:
    """
    Настройки дополнения.
    """
    target_deck_id: int = 1  # ID целевой колоды по умолчанию
    default_import_mode: str = "append"  # Режим импорта по умолчанию
    preview_lines: Optional[int] = None  # Количество строк для предпросмотра
    auto_backup: bool = True  # Автоматическое резервное копирование
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект в словарь для сохранения."""
        return {
            "target_deck_id": self.target_deck_id,
            "default_import_mode": self.default_import_mode,
            "preview_lines": self.preview_lines,
            "auto_backup": self.auto_backup
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AddonSettings":
        """Создает объект из словаря."""
        return cls(
            target_deck_id=data.get("target_deck_id", 1),
            default_import_mode=data.get("default_import_mode", "append"),
            preview_lines=data.get("preview_lines", 5),
            auto_backup=data.get("auto_backup", True)
        )