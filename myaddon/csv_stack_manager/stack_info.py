"""Stack metadata. CSV data lives only in the stack's file."""
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import Config
from localization import _


def format_timestamp(value: str) -> str:
    """Display stored ISO dates without fractional seconds."""
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return "—"


_INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def stack_filename(stem: str, stack_id: str, extension: str) -> str:
    """Keep the ID and extension intact even for long UTF-8 names."""
    suffix = f"_{stack_id}{extension}"
    stem = _INVALID_CHARS.sub("_", stem)
    limit = 255 - len(suffix.encode("utf-8"))
    stem = stem.encode("utf-8")[:limit].decode("utf-8", errors="ignore")
    return (stem or "stack") + suffix


@dataclass(frozen=True)
class StackInfo:
    id: str
    name: str
    filename: str
    added_date: str
    card_count: int
    last_used: Optional[str] = None

    @property
    def file_path(self) -> Path:
        """Only address this stack's own CSV inside user_files."""
        path = Path(Config().USER_FILES_FOLDER) / self.filename
        if (
            _INVALID_CHARS.search(self.filename)
            or path.suffix.lower() != ".csv"
            or not path.stem.endswith(f"_{self.id}")
            or path.is_symlink()
        ):
            raise ValueError(_("File not found: {path}").format(path=self.filename))
        return path
