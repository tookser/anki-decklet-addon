"""Create and select file-backed CSV stacks."""
import random
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from anki.collection import Collection

from config import Config
from csv_stack_manager.csv_importer import CSVImporter, ImportOptions, get_clipboard
from csv_stack_manager.stack_info import StackInfo, stack_filename
from csv_stack_manager.stack_info_decorated import StackInfoDecorated
from csv_stack_manager.stack_repository import StackRepository
from localization import _
from utils.validation import CSVValidator, ValidationResult


class StackManager:
    def __init__(self, col: Collection):
        self.col = col
        self.repository = StackRepository(col)

    def add_stack(self, name: str, file_path: str) -> StackInfoDecorated:
        source = Path(file_path)
        if not source.is_file():
            raise FileNotFoundError(_("File not found: {path}").format(path=file_path))
        if source.suffix.lower() != ".csv":
            raise ValueError(_("The file must have the .csv extension"))

        text, result = CSVValidator().read_and_validate(file_path)
        return self._save(name, source.stem, text, result, source.suffix)

    def add_stack_from_text(self, name: str, text: str) -> StackInfoDecorated:
        return self._save(name, name, text, CSVValidator().validate_content(text))

    def add_stack_from_clipboard(self) -> StackInfoDecorated:
        text = get_clipboard()
        if text is None:
            raise ValueError(_("Unknown error during import from the clipboard"))
        return self._save(_("(stack from clipboard)"), "clipboard", text,
                          CSVValidator().validate_content(text))

    def _save(self, name: str, stem: str, text: str, result: ValidationResult,
              extension: str = ".csv") -> StackInfoDecorated:
        if not result.is_valid:
            reason = result.errors[0] if result.errors else ""
            raise ValueError(_("The file is not a valid CSV: {reason}").format(reason=reason))

        stack_id = str(uuid.uuid4())
        stack = StackInfo(
            id=stack_id,
            name=name,
            filename=stack_filename(stem, stack_id, extension),
            card_count=result.row_count,
            added_date=datetime.now().isoformat(),
        )
        self.repository.add_stack(stack, text)
        return StackInfoDecorated(stack, result.warnings)

    def get_stack(self, stack_id: str) -> Optional[StackInfo]:
        return self.repository.get_stack_by_id(stack_id)

    def update_stack_usage(self, stack_id: str) -> bool:
        return self.repository.save_usage(stack_id)

    def get_random_stack(self) -> Optional[StackInfo]:
        stacks = self.repository.get_list_stacks()
        return random.choice(stacks) if stacks else None

    def preview_import(self, stack_id: str) -> tuple[List[str], bool]:
        stack = self.get_stack(stack_id)
        if not stack:
            return [], False
        try:
            lines, result = CSVImporter(self.col).preview_import(
                str(stack.file_path), ImportOptions(encoding=Config().INTERNAL_ENCODING)
            )
        except (OSError, ValueError):
            return [], False
        return lines, result.is_valid
