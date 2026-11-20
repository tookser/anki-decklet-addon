"""
Модели данных для менеджера стопок CSV.
"""
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# import aqt
from aqt import mw

from config import Config


# from csv_stack_manager.settings_manager import SettingsManager


# @dataclass
class StackInfo:
    """
    Информация о стопке CSV-файлов с карточками.
    """
    added_date: str  # TODO refactor
    added_date_date: datetime  # TODO refactor
    id: str
    name: str
    file_path: str
    content: str
    card_count: int
    last_used: Optional[str] = None

    def __init__(self,
                 id: str,
                 name: str,
                 file_path: str,
                 content: str,
                 added_date: str,
                 added_date_date: datetime,
                 card_count: int,
                 last_used: Optional[str] = None):
        self.id = id
        self.name = name
        self.file_path = file_path
        self.added_date = added_date
        self.added_date_date = added_date_date
        self.card_count = card_count
        self.last_used = last_used

        self.content = content

    # def update_last_used(self) -> None:
    #     """Обновляет дату последнего использования."""
    #     self.last_used = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """to dict"""
        return {
            **self.to_dict_without_content(),
            "content": self.content,
        }

    def to_dict_without_content(self) -> Dict[str, Any]:
        """to dict (exclude content field)"""
        return {
            "id": self.id,
            "name": self.name,
            "file_path": self.file_path,
            "added_date": self.added_date,
            "added_date_date": self.added_date_date,
            "last_used": self.last_used,
            "card_count": self.card_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StackInfo":
        """creates object from dict."""
        added_date_date = data.get("added_date", datetime.now().isoformat())
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            file_path=data.get("file_path", ""),
            added_date=data.get("added_date", datetime.now().isoformat()),
            added_date_date=datetime.fromisoformat(added_date_date),
            last_used=data.get("last_used"),
            card_count=data.get("card_count", 0),
            content=data.get("content", "")
        )

    def update_last_used(self, last_used: Optional[str]=None):
        if last_used is not None:
            self.last_used = last_used
        else:
            self.last_used = datetime.now().isoformat()

    # def save(self):
    #     with open(self.content_file_path, "w", encoding=Config().INTERNAL_ENCODING) as f:
    #         f.write(self.content)

    #
    # @property
    # def content(self) -> str:
    #     return self._content
    #     with open(self.content_file_path, "r", encoding=Config().INTERNAL_ENCODING) as f:
    #         return f.read()
    #
    # @content.setter
    # def content(self, content: str) -> None:
    #     self._content = content

    # @property
    # def preview(self) -> str:
    #     settings = SettingsManager(collection=mw.col)
    #     if settings.settings.preview_lines is not None:
    #         return '\n'.join(self.content.split('\n')[:settings.settings.preview_lines])
    #     else:
    #         return self.content
