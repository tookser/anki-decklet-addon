from PyQt6.QtWidgets import QDialog, QWidget, QVBoxLayout, QFormLayout, QHBoxLayout, QPushButton, \
    QMessageBox, QCheckBox

from config import Config
from csv_stack_manager import StackManager
from localization import _
from ui.dialogs import SMALL_DIALOG_SIZE
from utils.ui_utils import set_dialog_size


class SettingsDialog(QDialog):
    """
    Settings dialog window of this addon.
    """

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Инициализация диалога настроек.

        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        # self.original_settings = stack_manager.settings
        self.setup_ui(parent=parent)
        self.setup_connections()
        self.load_settings()

    def setup_ui(self, parent: QWidget):
        """Настройка пользовательского интерфейса."""
        self.setWindowTitle(_("CSV stack manager settings"))
        set_dialog_size(self, parent=parent, initial_size=SMALL_DIALOG_SIZE)
        # self.setMinimumSize(500, 300)
        self.setModal(True)

        # Основной layout
        layout = QVBoxLayout(self)

        # Форма настроек
        form_layout = QFormLayout()

        # Выбор целевой колоды по умолчанию
        # self.deck_combo = QComboBox()
        # self.deck_combo.setMinimumWidth(300)
        # form_layout.addRow(_("Default deck:"), self.deck_combo)

        # Debug mode
        self.debug_mode = QCheckBox(_("Debug mode (you'll need to restart Anki):"))
        form_layout.addRow(_("Debug mode (you'll need to restart Anki):"), self.debug_mode)

        # Количество строк для предпросмотра
        # self.preview_lines_spin = QComboBox()
        # self.preview_lines_spin.setEditable(True)
        # self.preview_lines_spin.addItems(["3", "5", "10", "15", "20"])
        # form_layout.addRow(_("Preview lines:"), self.preview_lines_spin)

        # Флажок автоматического резервного копирования
        # self.auto_backup_check = QCheckBox(_("Create backups automatically"))
        # form_layout.addRow("", self.auto_backup_check)

        layout.addLayout(form_layout)

        # Кнопки управления
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.save_button = QPushButton(_("Save"))
        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        """Настройка соединений сигналов и слотов."""
        self.save_button.clicked.connect(self.save_settings)
        self.cancel_button.clicked.connect(self.reject)

    def load_settings(self):
        """Загружает текущие настройки."""


        # Загружаем список колод
        # self.deck_combo.clear()
        # decks = self.stack_manager.get_deck_list()
        # for deck in decks:
        #     self.deck_combo.addItem(deck["name"], deck["id"])
        #
        # # Выбираем колоду по умолчанию
        # default_deck_id = self.original_settings.target_deck_id
        # for i in range(self.deck_combo.count()):
        #     if self.deck_combo.itemData(i) == default_deck_id:
        #         self.deck_combo.setCurrentIndex(i)
        #         break

        # debug mode
        self.debug_mode.setChecked(Config().DEBUG)

        # Устанавливаем количество строк предпросмотра
        # preview_lines = str(self.original_settings.preview_lines)
        # index = self.preview_lines_spin.findText(preview_lines)
        # if index >= 0:
        #     self.preview_lines_spin.setCurrentIndex(index)
        # else:
        #     self.preview_lines_spin.setEditText(preview_lines)

        # Устанавливаем флажок резервного копирования
        # self.auto_backup_check.setChecked(self.original_settings.auto_backup)

    def save_settings(self):
        """Сохраняет настройки."""
        try:
            # Получаем ID выбранной колоды
            Config().DEBUG = bool(self.debug_mode.isChecked())

            # Получаем количество строк предпросмотра
            # try:
            #     if self.preview_lines_spin.currentText().isdecimal():
            #         preview_lines = int(self.preview_lines_spin.currentText())
            #         if preview_lines <= 0:
            #             raise ValueError("Количество строк должно быть положительным")
            #     else:
            #         preview_lines = None
            # except ValueError:
            #     QMessageBox.warning(self, _("Error"),
            #                         _("The number of preview lines must be a positive number"))
            #     return

            # Создаем новые настройки
            # new_settings = AddonSettings(
            #     target_deck_id=deck_id,
            #     # default_import_mode=self.original_settings.default_import_mode,
            #     # preview_lines=preview_lines,
            #     # auto_backup=self.auto_backup_check.isChecked()
            # )

            # Сохраняем настройки
            # if self.stack_manager.update_settings(new_settings):
            self.accept()
            # else:
            #     QMessageBox.warning(self, _("Error"), _("Failed to save settings"))

        except Exception as e:
            QMessageBox.critical(self, _("Error"), _("Error saving settings: {error}").format(error=str(e)))
