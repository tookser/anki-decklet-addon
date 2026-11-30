"""
Reusable Widgets
"""
from typing import Optional

from aqt.qt import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QListWidget, QListWidgetItem, QSizePolicy, QMenu, Qt,
    QPushButton
)

from csv_stack_manager.stack_info import StackInfo
from csv_stack_manager.stack_manager import StackManager
from localization import _
from ui.signals import Signals

SIGNALS = Signals()

STACK_ID_ROLE: int = 1


# class StackPreviewWidget(QWidget):
#     """
#     Widget for previewing stack contents.
#     """
#
#     def __init__(self, parent=None):
#         """
#         Initialize the stack preview widget.
#
#         Args:
#             parent: Parent widget
#         """
#         super().__init__(parent)
#         self.stack = None
#         self.setup_ui()
#
#     def setup_ui(self):
#         """Set up the user interface."""
#         # Main layout
#         layout = QVBoxLayout(self)
#
#         # Header
#         self.title_label = QLabel(_("Stack preview"))
#         self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
#         layout.addWidget(self.title_label)
#
#         # Stack information
#         self.info_label = QLabel(_("Select a stack to view"))
#         self.info_label.setWordWrap(True)
#         layout.addWidget(self.info_label)
#
#         # Separator
#         line = QFrame()
#         line.setFrameShape(QFrame.Shape.HLine)
#         line.setFrameShadow(QFrame.Shadow.Sunken)
#         layout.addWidget(line)
#
#         # Content preview
#         self.preview_text = QTextEdit()
#         self.preview_text.setReadOnly(True)
#         self.preview_text.setPlaceholderText(_("Stack content preview..."))
#         self.preview_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
#         layout.addWidget(self.preview_text)
#
#     def set_stack(self, stack: Optional[StackInfo]):
#         """
#         Sets the stack for preview.
#
#         Args:
#             stack: Stack information
#         """
#         self.stack = stack
#
#         if not stack:
#             self.title_label.setText(_("Stack preview"))
#             self.info_label.setText(_("Select a stack to view"))
#             self.preview_text.clear()
#             return
#
#         # Update the header
#         self.title_label.setText(_("Preview: {name}").format(name=stack.name))
#
#         # Build the stack information
#         info_text = _("File: {path}").format(path=os.path.basename(stack.file_path)) + "\n"
#         info_text += _("Number of cards: {count}").format(count=stack.card_count) + "\n"
#         info_text += _("Date added: {date}").format(date=stack.added_date[:10])  # Date only
#
#         if stack.last_used:
#             info_text += "\n" + _("Last used: {date}").format(date=stack.last_used[:10])
#
#         self.info_label.setText(info_text)
#
#         # Show the content preview
#         if stack.preview:
#             self.preview_text.setPlainText(stack.preview)
#         else:
#             self.preview_text.setPlainText(_("Preview is not available"))
#
#     def clear(self):
#         """Clears the widget."""
#         self.set_stack(None)


class StackListWidget(QWidget):
    """
    Widget for list of stacks
    """

    def __init__(self, stack_manager: StackManager, parent=None):
        """
        Initialization
        
        Args:
            stack_manager: StackManager
            parent: parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_stack_id = None
        self._setup_ui()
        self._setup_connections()
        self._refresh_stacks()

    def _setup_ui(self):
        # main layout
        layout = QVBoxLayout(self)

        # header - text-header, delete button
        header_layout = QHBoxLayout()
        self.title_label = QLabel(_("Available stacks"))
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        header_layout.addWidget(self.title_label)

        # Add the delete button with a trash icon
        self.delete_button = QPushButton()
        # Try to use the standard Qt icon for deletion
        try:
            from aqt.qt import QStyle
            delete_icon = self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon)  # type: ignore
            self.delete_button.setIcon(delete_icon)
        except Exception:
            # If it fails, use text
            self.delete_button.setText(_("Delete"))
        self.delete_button.setToolTip(_("Delete this stack"))
        self.delete_button.setEnabled(False)
        header_layout.addWidget(self.delete_button)

        layout.addLayout(header_layout)

        # List of stacks
        self.stacks_list = QListWidget()

        self.stacks_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.stacks_list)

        # Count information
        self.count_label = QLabel(_("Total stacks: {count}").format(count=0))
        self.count_label.setStyleSheet("font-style: italic; color: gray;")
        layout.addWidget(self.count_label)

    def _setup_connections(self):
        """Set up signals and slots connections."""
        # self.stacks_list.currentItemChanged.connect(self.on_selection_changed)
        # necessary for absence of initial selection!
        self.stacks_list.itemSelectionChanged.connect(self.on_item_selection_changed)
        self.stacks_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.stacks_list.customContextMenuRequested.connect(self.show_context_menu)
        self.delete_button.clicked.connect(self.on_delete_button_clicked)
        SIGNALS.SIGNAL_STACK_LIST_CHANGED.connect(self._refresh_stacks)

    def _refresh_stacks(self):
        """Updates the list of stacks."""
        self.stacks_list.clear()

        stacks = self.stack_manager.repository.get_list_stacks()

        # Sort the stacks by date added (newest first)
        sorted_stacks = sorted(stacks, key=lambda s: s.added_date, reverse=True)

        for stack in sorted_stacks:
            # Build the item text
            item_text = stack.name

            # Add the card count
            if stack.card_count:
                item_text += _(" ({count} cards)").format(count=stack.card_count)

            # Add the last used date
            if stack.last_used:
                # Format the date
                try:
                    from datetime import datetime
                    last_used_date = datetime.fromisoformat(stack.last_used).date()
                    item_text += "\n" + _("Used: {date}").format(date=last_used_date.strftime('%d.%m.%Y'))
                except:
                    pass

            # Create the list item
            item = QListWidgetItem(item_text)
            item.setData(STACK_ID_ROLE, stack.id)  # Store the stack ID in UserRole

            # Add the item to the list
            self.stacks_list.addItem(item)

        # Update the counter
        self.count_label.setText(_("Total stacks: {count}").format(count=len(stacks)))

        # Select the first item if there is one, otherwise deactivate the delete button
        if self.stacks_list.count() == 0:
            # If the list is empty, deactivate the delete button
            self.delete_button.setEnabled(False)

    def get_selected_stack_id(self) -> Optional[str]:
        """
        Returns the selected stack ID.
        
        Returns:
            Selected stack ID or None
        """
        current_item = self.stacks_list.currentItem()
        if current_item:
            return current_item.data(STACK_ID_ROLE)
        return None

    def get_selected_stack(self) -> Optional[StackInfo]:
        """
        Returns the selected stack information.
        
        Returns:
            Selected stack information or None
        """
        stack_id = self.get_selected_stack_id()
        if stack_id:
            return self.stack_manager.get_stack(stack_id)
        return None

    # def select_stack_by_id(self, stack_id: str) -> bool:
    #     """
    #     Selects the stack by ID.
    #
    #     Args:
    #         stack_id: Stack ID to select
    #
    #     Returns:
    #         True if the stack was found and selected
    #     """
    #     for i in range(self.stacks_list.count()):
    #         item = self.stacks_list.item(i)
    #         if item and item.data(STACK_ID_ROLE) == stack_id:
    #             self.stacks_list.setCurrentItem(item)
    #             return True
    #     return False

    def on_delete_button_clicked(self):
        """Handles the delete button click."""
        stack_id = self.get_selected_stack_id()
        if stack_id:
            SIGNALS.SIGNAL_STACK_DELETE_REQUESTED.emit(stack_id)

    def on_item_selection_changed(self):
        """Handles the selection change in the list."""
        current_item = self.stacks_list.currentItem()
        if current_item:
            self.selected_stack_id = current_item.data(STACK_ID_ROLE)
            self.delete_button.setEnabled(True)
        else:
            self.selected_stack_id = None
            self.delete_button.setEnabled(False)

        # Emit the selection changed signal
        SIGNALS.SIGNAL_SELECTION_CHANGED.emit(self.selected_stack_id)

    def show_context_menu(self, position):
        """Shows the context menu for the stack list."""
        # Get the item under the cursor
        item = self.stacks_list.itemAt(position)
        if not item:
            return

        # Get the stack ID
        stack_id = item.data(STACK_ID_ROLE)
        if not stack_id:
            return

        # Create the context menu
        menu = QMenu(self)

        # Add the "Delete stack" action
        delete_action = menu.addAction(_("Delete stack"))

        # Show the menu and get the selected action
        action = menu.exec(self.stacks_list.mapToGlobal(position))

        # If the delete action is selected, emit the signal
        if action == delete_action:
            SIGNALS.SIGNAL_STACK_DELETE_REQUESTED.emit(stack_id)


class DefaultLabel(QLabel):
    """Label with default text"""

    def __init__(self, default_text=''):
        super().__init__(default_text)
        self.default_text = default_text

    def set_default_text(self):
        self.setText(self.default_text)


# class StackInfoWidget(QWidget):
#     """
#     Widget for displaying detailed stack information.
#     """
#
#     def __init__(self, parent=None):
#         """
#         Initialize the stack information widget.
#
#         Args:
#             parent: Parent widget
#         """
#         super().__init__(parent)
#         self.stack = None
#         self.setup_ui()
#
#     def setup_ui(self):
#         """Set up the user interface."""
#         # Main layout
#         layout = QVBoxLayout(self)
#
#         # Header
#         self.title_label = QLabel(_("Stack information"))
#         self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
#         layout.addWidget(self.title_label)
#
#         # Stack information
#         self.info_text = QTextEdit()
#         self.info_text.setReadOnly(True)
#         self.info_text.setMaximumHeight(150)
#         layout.addWidget(self.info_text)
#
#     def set_stack(self, stack: Optional[StackInfo]):
#         """
#         Sets the stack for displaying information.
#
#         Args:
#             stack: Stack information
#         """
#         self.stack = stack
#
#         if not stack:
#             self.title_label.setText(_("Stack information"))
#             self.info_text.clear()
#             return
#
#         # Update the header
#         self.title_label.setText(
#             _("Stack: {name}").format(name=stack.name) + " " +
#             _("({strings}) strings").format(strings=stack.card_count)  # TODO refactor
#         )
#
#         # Build the stack information
#         # info_text = _("Name: {name}").format(name=stack.name) + "\n"
#         # info_text += _("File: {path}").format(path=stack.file_path) + "\n"
#         # info_text += _("Number of cards: {count}").format(count=stack.card_count) + "\n"
#         info_text = _("Added: {date}").format(date=stack.added_date_iso) + "\n"
#
#         # if stack.last_used:
#         #     info_text += _("Date last used: {date}").format(date=stack.last_used) + "\n"
#
#         # file size
#         # try:
#         #     file_size = os.path.getsize(stack.file_path)
#         #     if file_size < 1024:
#         #         size_str = _("{count} bytes").format(count=file_size)
#         #     elif file_size < 1024 * 1024:
#         #         size_str = _("{size} KB").format(size=f"{file_size / 1024:.1f}")
#         #     else:
#         #         size_str = _("{size} MB").format(size=f"{file_size / (1024 * 1024):.1f}")
#         #
#         #     info_text += _("File size: {size}").format(size=size_str) + "\n"
#         # except:
#         #     pass
#
#         self.info_text.setPlainText(info_text)
#
#     def clear(self):
#         """Clears the widget."""
#         self.set_stack(None)


# what is it
class StackStatsWidget(QWidget):
    """
    Widget for displaying stack statistics.
    """

    def __init__(self, stack_manager: StackManager, parent=None):
        """
        Initialize the statistics widget.
        
        Args:
            stack_manager: Stack manager
            parent: Parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.setup_ui()
        self.update_stats()

    def setup_ui(self):
        """Set up the user interface."""
        # Main layout
        layout = QVBoxLayout(self)

        # Header
        self.title_label = QLabel(_("Statistics"))
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)

        # Statistics
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(120)
        layout.addWidget(self.stats_text)

    def update_stats(self):
        """Updates the statistics."""
        stacks = self.stack_manager.repository.get_list_stacks()

        # Calculate the statistics
        total_stacks = len(stacks)
        total_cards = sum(stack.card_count for stack in stacks)

        # Find the oldest and the newest stack
        oldest_stack = None
        newest_stack = None

        if stacks:
            sorted_stacks = sorted(stacks, key=lambda s: s.added_date)
            oldest_stack = sorted_stacks[0]
            newest_stack = sorted_stacks[-1]

        # Build the statistics text
        stats_text = _("Total stacks: {count}").format(count=total_stacks) + "\n"
        stats_text += _("Total cards: {count}").format(count=total_cards) + "\n"

        if oldest_stack:
            try:
                from datetime import datetime
                oldest_date = datetime.fromisoformat(oldest_stack.added_date).date()
                stats_text += _("Oldest: {name} ({date})").format(
                    name=oldest_stack.name, date=oldest_date.strftime('%d.%m.%Y')) + "\n"
            except:
                stats_text += _("Oldest: {name}").format(name=oldest_stack.name) + "\n"

        if newest_stack:
            try:
                from datetime import datetime
                newest_date = datetime.fromisoformat(newest_stack.added_date).date()
                stats_text += _("Newest: {name} ({date})").format(
                    name=newest_stack.name, date=newest_date.strftime('%d.%m.%Y'))
            except:
                stats_text += _("Newest: {name}").format(name=newest_stack.name)

        self.stats_text.setPlainText(stats_text)
