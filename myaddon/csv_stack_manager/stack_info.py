"""
Модели данных для менеджера стопок CSV.
"""
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any

from aqt import mw

# from csv_stack_manager.settings_manager import SettingsManager


@dataclass
class StackInfo:
    """
    Информация о стопке CSV-файлов с карточками.
    """
    added_date: str  # TODO refactor
    added_date_date: datetime  # TODO refactor
    id: str
    name: str
    file_path: str
    content: str  # FULL content of CSV-file
    card_count: int
    last_used: Optional[str] = None

    def update_last_used(self) -> None:
        """Обновляет дату последнего использования."""
        self.last_used = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект в словарь для сохранения."""
        return {
            "id": self.id,
            "name": self.name,
            "file_path": self.file_path,
            # "preview": self.preview,
            "content": self.content,
            "added_date": self.added_date,
            "added_date_date": self.added_date_date,
            "last_used": self.last_used,
            "card_count": self.card_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StackInfo":
        """Создает объект из словаря."""
        added_date_date = data.get("added_date", datetime.now().isoformat())
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            file_path=data.get("file_path", ""),
            content=data.get("content", ""),
            added_date=data.get("added_date", datetime.now().isoformat()),
            added_date_date=datetime.fromisoformat(added_date_date),
            last_used=data.get("last_used"),
            card_count=data.get("card_count", 0),
        )

    # @property
    # def preview(self) -> str:
    #     settings = SettingsManager(collection=mw.col)
    #     if settings.settings.preview_lines is not None:
    #         return '\n'.join(self.content.split('\n')[:settings.settings.preview_lines])
    #     else:
    #         return self.content
