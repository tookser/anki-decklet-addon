from PyQt6.QtWidgets import QDialog, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, \
    QMessageBox, QCheckBox

from config import Config
from csv_stack_manager import StackManager
from localization import _

class SettingsDialog(QDialog):
    """
    Settings dialog window of this addon.
    """

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Initialize the settings dialog.

        Args:
            stack_manager: Stack manager
            parent: Parent widget
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.setup_ui(parent=parent)
        self.setup_connections()
        self.load_settings()

    def setup_ui(self, parent: QWidget):
        """Set up the user interface."""
        self.setWindowTitle(_("CSV stack manager settings"))
        self.setModal(True)

        layout = QVBoxLayout(self)

        self.debug_mode = QCheckBox(_("Debug mode (you'll need to restart Anki)"))

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.save_button = QPushButton(_("Save"))
        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addWidget(self.debug_mode)
        layout.addLayout(buttons_layout)
        self.adjustSize()

    def setup_connections(self):
        """Set up signals and slots connections."""
        self.save_button.clicked.connect(self.save_settings)
        self.cancel_button.clicked.connect(self.reject)

    def load_settings(self):
        """Loads the current settings."""

        self.debug_mode.setChecked(Config().DEBUG)

    def save_settings(self):
        """Saves the settings."""
        try:
            Config().DEBUG = bool(self.debug_mode.isChecked())

            self.accept()

        except Exception as e:
            QMessageBox.critical(self, _("Error"), _("Error saving settings: {error}").format(error=str(e)))
