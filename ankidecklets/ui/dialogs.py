"""
Dialogs windows
"""
import os
from typing import Tuple

from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QPushButton, QCheckBox, QFileDialog, QMessageBox, QGroupBox,
    QSplitter, QFrame, QWidget, Qt, QSizePolicy
)
from aqt.utils import showInfo

from config import Config
from csv_stack_manager.stack_manager import StackManager
from csv_stack_manager.stack_info import format_timestamp
from localization import _
from ui.signals import signals
from ui.widgets import StackListWidget, DefaultLabel
from utils.file_utils import read_csv_preview, validate_csv_file
from utils.ui_utils import set_dialog_size

SIGNALS = signals()

BIG_DIALOG_SIZE = (1000, 700)
SMALL_DIALOG_SIZE = (800, 600)

class AddStackDialog(QDialog):
    """
    Dialog to add new stack
    """

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Initialize the add stack dialog.
        
        Args:
            stack_manager: Stack manager
            parent: Parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_file_path = ""
        self.setup_ui(parent=parent)
        self.setup_connections()

    def setup_ui(self, *, parent: QWidget):
        """Set up the user interface."""
        self.setWindowTitle(_("Add CSV stack"))
        set_dialog_size(self, parent=parent, initial_size=SMALL_DIALOG_SIZE)
        # self.setMinimumSize(600, 400)
        self.setModal(True)

        # Main layout
        layout = QVBoxLayout(self)

        # Input form
        form_layout = QFormLayout()
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        # Field for stack name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(_("Enter stack name"))
        form_layout.addRow(_("Name:"), self.name_edit)

        # Field for file select
        file_layout = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        self.file_path_edit.setPlaceholderText(_("Select a CSV file..."))
        self.browse_button = QPushButton(_("Browse..."))
        file_layout.addWidget(self.file_path_edit)
        file_layout.addWidget(self.browse_button)
        form_layout.addRow(_("File:"), file_layout)

        layout.addLayout(form_layout)

        # Preview group
        preview_group = QGroupBox(_("Preview"))
        preview_layout = QVBoxLayout()

        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText(_("Preview of the first lines of the CSV file..."))
        preview_layout.addWidget(self.preview_text)

        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group, 1)

        # Control buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.add_button = QPushButton(_("Add"))
        self.add_button.setEnabled(False)

        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        """setup signals and slots connections"""
        self.browse_button.clicked.connect(self.browse_file)
        self.file_path_edit.textChanged.connect(self.on_file_path_changed)
        self.name_edit.textChanged.connect(self.on_form_changed)
        self.add_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def browse_file(self):
        """Open file select dialog."""
        file_path, _filter = QFileDialog.getOpenFileName(
            self,
            _("Select a CSV file"),
            "",
            _("CSV files (*.csv);;All files (*)")
        )

        if file_path:
            self.selected_file_path = file_path
            self.file_path_edit.setText(file_path)

            # Automatically fills by file name
            if not self.name_edit.text():
                file_name = os.path.basename(file_path)
                name_without_ext = os.path.splitext(file_name)[0]
                self.name_edit.setText(name_without_ext)

            # Show preview
            self.update_preview()

    def on_file_path_changed(self):
        """Handles the file path change."""
        self.on_form_changed()

    def on_form_changed(self):
        """Checks whether the add button can be activated."""
        has_name = bool(self.name_edit.text().strip())
        has_file = bool(self.file_path_edit.text().strip())
        self.add_button.setEnabled(has_name and has_file)

    def update_preview(self):
        """Updates the file preview."""
        if not self.selected_file_path:
            self.preview_text.clear()
            return

        try:
            # Validate the file
            is_valid, error_message = validate_csv_file(self.selected_file_path)
            if not is_valid:
                self.preview_text.setPlainText(_("CSV validation error: {error}").format(error=error_message))
                return

            # Get the preview
            preview_lines = read_csv_preview(
                self.selected_file_path,
                # max_lines=self.stack_manager.settings.preview_lines
                max_lines=None

            )

            if preview_lines:
                self.preview_text.setPlainText("\n".join(preview_lines))
            else:
                self.preview_text.setPlainText(_("The file is empty"))

        except Exception as e:
            self.preview_text.setPlainText(_("Error reading file: {error}").format(error=str(e)))

    def get_stack_data(self) -> Tuple[str, str]:
        """
        Returns the data for creating a stack.
        
        Returns:
            Tuple (name, file path)
        """
        return self.name_edit.text().strip(), self.selected_file_path


class AddStackFromTextEditDialog(QDialog):

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Initialize the add stack dialog.

        Args:
            stack_manager: Stack manager
            parent: Parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_file_path = ""
        self.setup_ui(parent)
        self.setup_connections()

    def setup_ui(self, parent: QWidget):
        """Set up the user interface."""
        self.setWindowTitle(_("Enter a stack in the text field"))
        set_dialog_size(self, parent=parent, initial_size=SMALL_DIALOG_SIZE)
        self.setModal(True)

        # Main layout
        layout = QVBoxLayout(self)

        # Form for entering data
        form_layout = QFormLayout()
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        # Field for stack name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(_("Enter stack name"))
        form_layout.addRow(_("Name:"), self.name_edit)
        layout.addLayout(form_layout)

        # Field for file select

        # file_layout = QHBoxLayout()
        # self.file_path_edit = QLineEdit()
        # self.file_path_edit.setReadOnly(True)
        # self.file_path_edit.setPlaceholderText("Select a CSV file...")
        # self.browse_button = QPushButton("Browse...")
        # file_layout.addWidget(self.file_path_edit)
        # file_layout.addWidget(self.browse_button)
        # form_layout.addRow("File:", file_layout)

        # Preview group
        input_group = QGroupBox(_("Input field"))
        input_layout = QVBoxLayout()

        self.input_text = QTextEdit()
        self.input_text.setReadOnly(False)
        self.input_text.setPlaceholderText("")
        input_layout.addWidget(self.input_text)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group, 1)

        # Control buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.add_button = QPushButton(_("Add"))
        # self.add_button.setEnabled(False)

        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        self.add_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def get_text(self) -> str:
        """
        Get the .csv contents from the input window

        Returns:
            TextEdit contents
        """
        if Config().DEBUG:
            showInfo(self.input_text.toPlainText())
        return self.input_text.toPlainText()

    def get_name(self) -> str:
        return self.name_edit.text().strip() or _("Anonymous stack")


class ImportStackDialog(QDialog):
    """
    Dialog to select existing stack
    """

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Initialize the stack selection dialog.
        
        Args:
            stack_manager: Stack manager
            parent: Parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_stack_id = None
        self.setup_ui(parent=parent)
        self.setup_connections()

    def setup_ui(self, parent: QWidget):
        """Set up the user interface."""
        self.setWindowTitle(_("Select stack to import"))
        # self.setMinimumSize(1000, 600)
        set_dialog_size(self, parent=parent, initial_size=BIG_DIALOG_SIZE)
        self.setModal(True)

        # Main layout
        layout = QVBoxLayout(self)

        # Splitter for the list and the preview
        splitter = QSplitter()

        # Left part - list of stacks
        left_widget = QFrame()
        left_layout = QVBoxLayout(left_widget)


        self.stacks_list_widget = StackListWidget(self.stack_manager, self)
        left_layout.addWidget(self.stacks_list_widget)

        # Right part - preview
        right_widget = QFrame()
        right_layout = QVBoxLayout(right_widget)

        self.preview_label = DefaultLabel(_("Preview:"))
        self.preview_label.setTextFormat(Qt.TextFormat.PlainText)
        self.preview_label.setWordWrap(True)
        self.preview_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.preview_label.setMaximumHeight(self.preview_label.fontMetrics().lineSpacing() * 3)
        right_layout.addWidget(self.preview_label)

        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        right_layout.addWidget(self.preview_text)

        # Add the widgets to the splitter
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setChildrenCollapsible(False)
        splitter.setSizes([320, 680])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter, 1)

        # Delete after import checkbox
        self.delete_after_import_check = QCheckBox(_("Delete after import"))
        layout.addWidget(self.delete_after_import_check)

        # Control buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.import_button = QPushButton(_("Import"))
        self.import_button.setEnabled(False)

        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.import_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        """Set up signals and slots connections."""
        SIGNALS.SIGNAL_SELECTION_CHANGED.connect(self.on_stack_selected)
        SIGNALS.SIGNAL_STACK_DELETE_REQUESTED.connect(self.on_stack_delete_requested)
        SIGNALS.SIGNAL_STACK_LIST_CHANGED.connect(self.on_delete_stack)
        self.import_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self.stacks_list_widget.stacks_list.itemDoubleClicked.connect(self.import_button.click)

    def on_stack_selected(self, stack_id):
        """Handles the selection of a stack from the list."""
        self.selected_stack_id = stack_id

        # Update the preview
        stack = self.stack_manager.get_stack(self.selected_stack_id) if self.selected_stack_id else None
        if stack:
            self.preview_label.setText(
                _('Stack "{name}"').format(name=stack.name) + ' ' +
                _("({lines} lines)").format(lines=stack.card_count) + ' ' +
                format_timestamp(stack.added_date)
            )
            self.preview_label.setToolTip(self.preview_label.text())
            try:
                preview_text = stack.file_path.read_text(encoding=Config().INTERNAL_ENCODING)
            except (OSError, ValueError) as error:
                self.preview_text.setPlainText(_("Error reading file: {error}").format(error=error))
                self.import_button.setEnabled(False)
                return

            if stack.last_used:
                last_used = _("Date last used: {date}").format(date=format_timestamp(stack.last_used))
                preview_text = f"{last_used}\n===\n{preview_text}"

            self.preview_text.setPlainText(preview_text)
            self.import_button.setEnabled(True)
        else:
            self.preview_label.set_default_text()
            self.preview_text.clear()
            self.import_button.setEnabled(False)

    def on_stack_delete_requested(self, stack_id):
        """Handles a stack deletion request from the context menu."""
        # A context-menu target may differ from the selected import row.
        if not stack_id:
            return

        # Get the stack information
        stack = self.stack_manager.get_stack(stack_id)
        if not stack:
            return

        # Show a confirmation dialog
        reply = QMessageBox.question(
            self,
            _("Confirm deletion"),
            _("Are you sure you want to delete the stack \"{name}\"?\n\nThis action cannot be undone.").format(
                name=stack.name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Delete the stack
            try:
                success = self.stack_manager.repository.remove_stack(stack_id)
            except (OSError, ValueError) as error:
                QMessageBox.warning(self, _("Deletion error"), str(error))
                return
            if success:
                # Show a message about successful deletion
                SIGNALS.SIGNAL_STACK_LIST_CHANGED.emit(stack_id)
                QMessageBox.information(
                    self,
                    _("Deleted successfully"),
                    _("Stack \"{name}\" has been deleted successfully.").format(name=stack.name)
                )


            else:
                # Show an error message
                QMessageBox.warning(
                    self,
                    _("Deletion error"),
                    _("Failed to delete the stack \"{name}\".").format(name=stack.name)
                )

    def on_delete_stack(self):
        """When stack deleted"""
        # Update the list of stacks

        # Reset the selection
        self.selected_stack_id = None
        self.preview_label.set_default_text()
        self.preview_text.clear()
        self.import_button.setEnabled(False)

    def get_selected_data(self) -> Tuple[str, bool]:
        """
        Returns the selected stack data.
        
        Returns:
            Tuple (stack ID, delete after import flag)
        """
        delete_after_import = self.delete_after_import_check.isChecked()
        if self.selected_stack_id is None:
            return "", delete_after_import
        return self.selected_stack_id, delete_after_import
