"""
stack manager
stack stores in collection (metadata such as name etc.) AND in user_files folder
"""
import datetime
import os
import random
import tempfile
import uuid
from typing import List, Optional

from anki.collection import Collection
from anki.utils import tmpfile

from config import Config
from csv_stack_manager.csv_importer import CSVImporter, ImportOptions, ImportMode, \
    get_clipboard
from csv_stack_manager.stack_info import StackInfo
from csv_stack_manager.stack_info_decorated import StackInfoDecorated
from csv_stack_manager.stack_repository import StackRepository
from localization import _
from logger_builder import get_logger
from utils.file_utils import detect_encoding
from utils.validation import CSVValidator

logger = get_logger("stack_manager")


class StackManager:
    def __init__(self, col: Collection):
        self.col = col
        self.repository = StackRepository(col)

    def add_stack(self, name: str, file_path: str) -> StackInfoDecorated:
        """
        Add stack from file

        Args:
            name: Stack name
            file_path: Path to the file

        Returns:
            Added deck with info about adding

        Raises:
            FileNotFoundError: file not found
            ValueError: file is not valid csv
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(_("File not found: {path}").format(path=file_path))

        # Check that it is a CSV file
        if not file_path.lower().endswith('.csv'):
            raise ValueError(_("The file must have the .csv extension"))

        # Validate the file
        result = CSVValidator().validate_file(file_path)
        if not result.is_valid:
            reason = result.errors[0] if result.errors else ""
            raise ValueError(_("The file is not a valid CSV: {reason}").format(reason=reason))

        # Read the full file contents
        try:
            with open(file_path, 'rb') as file:
                raw = file.read()
            content = raw.decode(result.encoding)
        except Exception as e:
            raise ValueError(_("Failed to read the file contents: {error}").format(error=e))

        # Create a new stack
        stack = StackInfo(
            id=str(uuid.uuid4()),
            name=name,
            file_path=file_path,
            content=content,
            card_count=result.row_count,
            added_date=datetime.datetime.now().isoformat(),
        )

        self.repository.add_stack(stack)

        return StackInfoDecorated(stack, result.warnings)

    def add_stack_from_text(self, name: str, text: str) -> StackInfoDecorated:
        """
        Adds a stack from text
        """

        temp_file_name: str = tmpfile(suffix='stacklet_from_text.csv')
        with open(temp_file_name, 'w', encoding=Config().INTERNAL_ENCODING) as file:
            file.write(text)
        return self.add_stack(name, temp_file_name)

    def get_stack(self, stack_id: str) -> Optional[StackInfo]:
        """
        Returns the stack by ID.
        TODO remove
        
        Args:
            stack_id: Stack ID
            
        Returns:
            The found stack or None
        """
        return self.repository.get_stack_by_id(stack_id)

    def update_stack_usage(self, stack_id: str) -> bool:
        """
        Updates the stack's last used date.
        
        Args:
            stack_id: Stack ID
            
        Returns:
            True if the date was updated, False if the stack is not found
        """
        stack = self.get_stack(stack_id)
        if stack:
            stack.update_last_used()
            return self.repository.save_usage(stack)
        return False

    def get_random_stack(self) -> Optional[StackInfo]:
        """
        Returns a random stack.
        
        Returns:
            A random stack or None if there are no stacks
        """
        stacks = self.repository.get_list_stacks()
        return random.choice(stacks) if stacks else None

    def preview_import(self, stack_id: str) -> tuple[List[str], bool]:
        """
        Creates an import preview for the stack.
        
        Args:
            stack_id: Stack ID
            
        Returns:
            Tuple (preview lines, whether validation is successful)
        """
        stack = self.get_stack(stack_id)
        if not stack:
            return [], False

        # Check that the StackInfo object has content
        if not stack.content:
            # If there is no content, check that the file exists on disk
            if not os.path.exists(stack.file_path):
                return [], False

            # Read the content from the file
            encoding = detect_encoding(stack.file_path) or 'utf-8'
            try:
                with open(stack.file_path, 'r', encoding=encoding) as file:
                    content = file.read()
            except Exception:
                return [], False
        else:
            # Use the saved content
            content = stack.content

        # Create the importer and options
        importer = CSVImporter(self.col)
        options = ImportOptions()

        # Get the preview
        preview_lines, validation_result = importer.preview_import(stack.file_path, options, content=content)

        return preview_lines, validation_result.is_valid

    def add_stack_from_clipboard(self) -> StackInfoDecorated:
        """
        Adds a new stack from the clipboard contents.

        Returns:
            The created stack

        Raises:
            ValueError: If the clipboard contains invalid data or an error occurred
        """
        logger.debug("Starting the add_stack_from_clipboard function")

        logger.debug("Getting data from the clipboard")
        clipboard_content = get_clipboard()

        if clipboard_content is None:
            logger.error("Failed to get data from the clipboard")
            raise ValueError(_("Unknown error during import from the clipboard"))

        logger.debug(f"Clipboard content received, length: {len(clipboard_content)} characters")

        temp_file_path = ""
        try:
            logger.debug("Creating a temporary file for the clipboard content")
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as temp_file:
                temp_file.write(clipboard_content)
                temp_file_path = temp_file.name
            logger.debug(f"Temporary file created: {temp_file_path}")

            logger.debug("Adding the stack from the temporary file")
            stack_info_decorated = self.add_stack(_("(stack from clipboard)"), temp_file_path)
            logger.debug(
                f"Stack created: name={stack_info_decorated.stack_info.name}, id={stack_info_decorated.stack_info.id}, card_count={stack_info_decorated.stack_info.card_count}")
            return stack_info_decorated
        finally:
            if temp_file_path and os.path.exists(temp_file_path):
                os.remove(temp_file_path)
