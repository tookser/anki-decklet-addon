"""
Data models for the CSV stack manager.
"""
import uuid
from datetime import datetime
from typing import Optional, Dict, Any


def format_timestamp(value: str) -> str:
    """Display stored ISO dates without fractional seconds."""
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return "—"


class StackInfo:
    """
    Stack dataclass
    """
    added_date: str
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
                 card_count: int,
                 last_used: Optional[str] = None):
        self.id = id
        self.name = name
        self.file_path = file_path
        self.added_date = added_date
        self.card_count = card_count
        self.last_used = last_used

        self.content = content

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
            "last_used": self.last_used,
            "card_count": self.card_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StackInfo":
        """creates object from dict."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            file_path=data.get("file_path", ""),
            added_date=data.get("added_date", datetime.now().isoformat()),
            last_used=data.get("last_used"),
            card_count=data.get("card_count", 0),
            content=data.get("content", "")
        )

    def update_last_used(self, last_used: Optional[str] = None):
        if last_used is not None:
            self.last_used = last_used
        else:
            self.last_used = datetime.now().isoformat()

    @property
    def readable_filename(self):  # todo: make platform universal name cleaning
        return self.file_path