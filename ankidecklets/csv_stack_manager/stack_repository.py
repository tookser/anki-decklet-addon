"""Store stack metadata in the collection and one UTF-8 CSV per stack."""
from dataclasses import asdict
from datetime import datetime
from typing import List, Optional

from anki.collection import Collection

from config import Config
from csv_stack_manager.stack_info import StackInfo


class StackRepository:
    def __init__(self, collection: Collection):
        self.col = collection

    def _get_all_meta(self) -> list:
        return self.col.get_config(Config().CONFIG_KEY, {}).get("stacks", [])

    def _save_all_meta(self, meta: list) -> None:
        current = self.col.get_config(Config().CONFIG_KEY, {})
        self.col.set_config(Config().CONFIG_KEY, {**current, "stacks": meta})

    def get_list_stacks(self) -> List[StackInfo]:
        # Older entries have no managed filename. Leave them untouched.
        return [StackInfo(**row) for row in self._get_all_meta() if "filename" in row]

    def has_stacks(self) -> bool:
        return any("filename" in row for row in self._get_all_meta())

    def get_stack_by_id(self, stack_id: str) -> Optional[StackInfo]:
        for row in self._get_all_meta():
            if "filename" in row and row["id"] == stack_id:
                return StackInfo(**row)
        return None

    def add_stack(self, stack: StackInfo, content: str) -> None:
        meta = self._get_all_meta()
        if any(row.get("id") == stack.id for row in meta):
            raise ValueError(f"Duplicate stack ID: {stack.id}")

        path = stack.file_path
        # Exclusive creation must succeed before we can roll back our own file.
        file = path.open("x", encoding=Config().INTERNAL_ENCODING, newline="")
        try:
            with file:
                file.write(content)
            self._save_all_meta([*meta, asdict(stack)])
        except Exception:
            path.unlink(missing_ok=True)
            raise

    def remove_stack(self, stack_id: str) -> bool:
        meta = self._get_all_meta()
        for i, row in enumerate(meta):
            if "filename" in row and row["id"] == stack_id:
                path = StackInfo(**row).file_path
                self._save_all_meta(meta[:i] + meta[i + 1:])
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    self._save_all_meta(meta)
                    raise
                return True
        return False

    def save_usage(self, stack_id: str) -> bool:
        """Update metadata without opening the CSV."""
        meta = list(self._get_all_meta())
        for i, row in enumerate(meta):
            if "filename" in row and row["id"] == stack_id:
                meta[i] = {**row, "last_used": datetime.now().isoformat()}
                self._save_all_meta(meta)
                return True
        return False
