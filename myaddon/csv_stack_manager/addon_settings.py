from dataclasses import dataclass
from typing import Optional, Dict, Any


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
