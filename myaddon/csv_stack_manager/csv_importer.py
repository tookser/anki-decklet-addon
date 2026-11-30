"""
Module for importing CSV files into Anki.
"""
import os
import tempfile
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict, Any, Tuple

from anki.collection import ImportCsvRequest, Collection
# from anki.import_export_pb2 import CsvMetadata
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


# CsvMetadata.
# t = CsvMetadata(
#     delimiter=CsvMetadata.Delimiter.TAB,
#     # delimiter=CsvMetadata.Delimiter.COMMA,
#
# force_delimiter = False,
# # global_tags: collections.abc.Iterable[builtins.str] | None = ...,
# # updated_tags: collections.abc.Iterable[builtins.str] | None = ...,
# dupe_resolution = CsvMetadata.DupeResolution.DUPLICATE,
#     is_html=False,
#     force_is_html=False,
#     match_scope=CsvMetadata.MatchScope.NOTETYPE_AND_DECK,
# column_labels=None,
# # column_labels: collections.abc.Iterable[builtins.str] | None = ...,
# global_notetype=CsvMetadata.MappedNotetype
# global_notetype: global___CsvMetadata.MappedNotetype | None = ...,
#
# deck_id: builtins.int = ...,
# # deck_column: builtins.int = ...,
# # notetype_column: builtins.int = ...,
# # tags_column: builtins.int = ...,
# # preview: collections.abc.Iterable[anki.generic_pb2.StringList] | None = ...,
# # guid_column: builtins.int = ...,
#
# )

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

    def import_csv(self, options: ImportOptions, content: str) -> ImportResult:
        """
        Imports a CSV file into Anki.
        
        Args:
            options: Import options
            content: CSV file contents as a string (optional)
            
        Returns:
            Import result
        """
        result = ImportResult(success=False, message=_("Import has not started"))

        try:
            # If content is not provided, check the file existence
            # if content is None:
            #     if not os.path.exists(file_path):
            #         result.message = f"File not found: {file_path}"
            #         return result
            #
            #     # Detect encoding and delimiter if not specified
            #     encoding = options.encoding or detect_encoding(file_path)
            #     delimiter = options.delimiter or detect_delimiter(file_path, encoding)
            #
            #     # Validate the file
            #     validation_result = self.validate_file(file_path)
            #     if not validation_result.is_valid:
            #         result.message = "CSV file validation error"
            #         result.errors = validation_result.errors
            #         return result
            #
            #     # Get CSV metadata
            #     metadata = self.collection.get_csv_metadata(
            #         path=file_path,
            #         delimiter=None
            #     )
            #
            #     # Create the import request
            #     request = ImportCsvRequest(
            #         path=file_path,
            #         metadata=metadata
            #     )
            #
            #     # Perform the import
            #     response = self.collection.import_csv(request)
            # else:
            # Work with the provided content
            # Create a temporary file for the import
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
                temp_file.write(content)
                temp_file_path = temp_file.name

            try:
                # Get CSV metadata
                metadata = self.collection.get_csv_metadata(
                    path=temp_file_path,
                    delimiter=None,
                    # delimiter=delimiter
                )

                # Create the import request
                request = ImportCsvRequest(
                    path=temp_file_path,
                    metadata=metadata
                )

                # Perform the import
                response = self.collection.import_csv(request)
            finally:
                # Delete the temporary file
                os.unlink(temp_file_path)

            # Build the result
            result.success = True
            result.message = _("Import completed successfully")

            result.imported_count = int(response.log.NEW_FIELD_NUMBER)
            result.updated_count = int(response.log.UPDATED_FIELD_NUMBER)
            # result.skipped_count = response.log.NUM
            result.skipped_count = 0  # TODO clean up/fix - currently does not work correctly
            # result.error_count = response.log.duplicates
            result.error_count = 0

            # Add tags to the imported cards
            if options.tags:
                self._add_tags_to_imported_cards(options.tags, response.log.new)

        except Exception as e:
            result.success = False
            result.message = _("Import error: {error}").format(error=str(e))
            if result.errors is None:
                result.errors = []
            result.errors.append(str(e))  # type: ignore
            logger.exception('exception', exc_info=e)

        return result

    def preview_import(self, file_path: str, options: ImportOptions, content: Optional[str] = None,
                       max_preview_lines: Optional[int] = None) -> Tuple[List[str], ValidationResult]:
        """
        Creates an import preview.
        
        Args:
            file_path: Path to the file
            options: Import options
            content: CSV file contents as a string (optional)
            max_preview_lines: Maximum number of preview lines
            
        Returns:
            Tuple (preview lines, validation result)
        """
        if content is None:
            # Work with the file on disk
            # Detect encoding and delimiter
            encoding = options.encoding or detect_encoding(file_path)
            delimiter = options.delimiter or detect_delimiter(file_path, encoding)

            # Get the preview
            preview_lines = read_csv_preview(
                file_path,
                max_lines=max_preview_lines,
                encoding=encoding,
                delimiter=delimiter
            )

            # Validate the file
            validation_result = self.validate_file(file_path)
        else:
            # Work with the provided content
            # Detect the delimiter
            delimiter = options.delimiter or detect_delimiter(content)

            # Get the preview from the content
            preview_lines = []
            if content:
                lines = content.split('\n')
                if max_preview_lines:
                    lines = lines[:max_preview_lines]
                for i, line in enumerate(lines):
                    if line.strip():
                        preview_lines.append(line)

            # Validate the content
            validation_result = self.validator.validate_content(content)

        return preview_lines, validation_result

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
    """
    Imports data from the clipboard and checks that it is valid CSV data.
    
    Returns:
        Tuple (success, data or error message)
    """
    logger.debug("Starting the get_clipboard function")
    try:
        # Get access to the clipboard
        logger.debug("Trying to get access to the clipboard")
        clipboard = QApplication.clipboard()
        if clipboard is None:
            logger.error("Failed to get access to the clipboard")
            return None

        logger.debug("Clipboard access obtained, getting text")
        # Get text from the clipboard
        clipboard_text = clipboard.text()
        if not clipboard_text or not clipboard_text.strip():
            logger.warning("The clipboard is empty or contains only whitespace characters")
            return None

        logger.debug(f"Text received from the clipboard, length: {len(clipboard_text)} characters")
        logger.debug(f"First 100 characters from the clipboard: {clipboard_text[:100]}")

        # Check that it is valid CSV data
        logger.debug("Validating the clipboard content as CSV")
        validator = CSVValidator()
        validation_result = validator.validate_content(clipboard_text)

        if not validation_result.is_valid:
            error_message = _("The clipboard data is not valid CSV")
            if validation_result.errors:
                error_message += f": {validation_result.errors[0]}"
            logger.error(f"Validation error: {error_message}")
            logger.debug(f"Validation errors: {validation_result.errors}")
            return None

        logger.debug("Clipboard content validation passed successfully")
        # If all checks passed, return the data
        return clipboard_text

    except Exception as e:
        logger.exception(f"Exception while getting data from the clipboard: {e}", exc_info=True)
        logger.error(f"Error while importing from the clipboard: {e}")
        return None
