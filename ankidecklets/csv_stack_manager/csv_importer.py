"""
Module for importing CSV files into Anki.
"""
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict, Any, Tuple

from anki.collection import ImportCsvRequest, Collection
from aqt.qt import QApplication

from localization import _
from logger_builder import get_logger
from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview
from utils.validation import CSVValidator, ValidationResult

logger = get_logger("csv_importer")


class ImportMode(Enum):  # TODO deprecate
    """CSV import modes."""
    APPEND = "append"  # Append to existing cards
    UPDATE = "update"  # Update existing cards
    REPLACE = "replace"  # Replace existing cards


@dataclass
class ImportOptions:  # TODO deprecate
    """CSV file import options."""
    deck_id: int = 1  # target deck ID
    import_mode: ImportMode = ImportMode.APPEND
    encoding: Optional[str] = None  # Encoding (None for auto-detection)
    delimiter: Optional[str] = None  # Delimiter (None for auto-detection)
    is_html: bool = False  # Whether the file contains HTML
    allow_duplicates: bool = False  # Allow duplicates
    update_existing: bool = True  # Update existing cards
    tags: Optional[List[str]] = None  # Tags to add to cards

    def __post_init__(self):
        """Initialize default fields."""
        if self.tags is None:
            self.tags = []


@dataclass
class ImportResult:
    """CSV file import result."""
    success: bool
    message: str
    imported_count: int = 0
    updated_count: int = 0
    skipped_count: int = 0
    error_count: int = 0
    errors: Optional[List[str]] = None

    def __post_init__(self):
        """Initialize default fields."""
        if self.errors is None:
            self.errors = []


class CSVImporter:
    """
    Class for importing CSV files into Anki.
    """

    def __init__(self, collection: Collection):
        """
        Initialize the importer.
        
        Args:
            collection: Anki collection
        """
        self.collection = collection
        self.validator = CSVValidator()

    def validate_file(self, file_path: str) -> ValidationResult:
        """
        Validates the CSV file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Validation result
        """
        return self.validator.validate_file(file_path)

    def import_csv(self, file_path: str, options: ImportOptions) -> ImportResult:
        """Pass the existing CSV directly to Anki."""
        result = ImportResult(success=False, message=_("Import has not started"))
        try:
            metadata = self.collection.get_csv_metadata(path=file_path, delimiter=None)
            request = ImportCsvRequest(path=file_path, metadata=metadata)
            response = self.collection.import_csv(request)

            # Build the result
            result.success = True
            result.message = _("Import completed successfully")

            result.imported_count = len(response.log.new)
            result.updated_count = len(response.log.updated)
            result.skipped_count = len(response.log.duplicate) if hasattr(response.log, "duplicate") else len(
                getattr(response.log, "duplicates", ())
            )
            logger.info("CSV import: new=%d updated=%d duplicates=%d",
                        result.imported_count, result.updated_count, result.skipped_count)

            # Add tags to the imported cards
            if options.tags:
                self._add_tags_to_imported_cards(options.tags, response.log.new)

        except Exception as e:
            result.success = False
            result.message = _("Import error: {error}").format(error=str(e))
            if result.errors is None:
                result.errors = []
            result.errors.append(str(e))  # type: ignore
            logger.exception('CSV import failed')

        return result

    def preview_import(self, file_path: str, options: ImportOptions,
                       max_preview_lines: Optional[int] = None) -> Tuple[List[str], ValidationResult]:
        """Read the preview from the same file that will be imported."""
        encoding = options.encoding or detect_encoding(file_path)
        delimiter = options.delimiter or detect_delimiter(file_path, encoding)
        lines = read_csv_preview(file_path, max_lines=max_preview_lines,
                                 encoding=encoding, delimiter=delimiter)
        return lines, self.validate_file(file_path)

    def get_deck_info(self, deck_id: int) -> Optional[Dict[str, Any]]:
        """
        Gets deck information.
        
        Args:
            deck_id: Deck ID
            
        Returns:
            Deck information or None if the deck is not found
        """
        raise NotImplementedError
        deck_list = self.settings_manager.get_deck_list()
        for deck in deck_list:
            if deck["id"] == deck_id:
                return deck
        return None

    def get_all_decks(self) -> List[Dict[str, Any]]:
        """
        Gets the list of all decks.
        
        Returns:
            List of decks
        """
        raise NotImplementedError
        return self.settings_manager.get_deck_list()

    def _add_tags_to_imported_cards(self, tags: List[str], note_ids: List[int]) -> None:
        """
        Adds tags to the imported cards.
        
        Args:
            tags: List of tags
            note_ids: IDs of the imported notes
        """
        try:
            for note_id in note_ids:
                from anki.notes import NoteId
                note = self.collection.get_note(NoteId(note_id))
                for tag in tags:
                    note.add_tag(tag)
                self.collection.update_note(note)
        except Exception as e:
            # Log the error but do not interrupt the import
            print(f"Error while adding tags: {e}")


def get_clipboard() -> Optional[str]:
    """Read text once. StackManager validates it before saving."""
    clipboard = QApplication.clipboard()
    return clipboard.text() if clipboard is not None else None
