"""
Dialogs windows
"""
import os
from typing import Tuple

from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QComboBox,
    QCheckBox, QFileDialog, QMessageBox, QGroupBox,
    QSplitter, QFrame, QWidget
)
from aqt.utils import showInfo

from config import Config
from csv_stack_manager import AddonSettings
from csv_stack_manager.stack_manager import StackManager
from localization import _
from ui.signals import Signals
from ui.widgets import StackListWidget, DefaultLabel
from utils.file_utils import read_csv_preview, validate_csv_file
from utils.ui_utils import set_dialog_size

SIGNALS = Signals()

BIG_DIALOG_SIZE = (1000, 700)
SMALL_DIALOG_SIZE = (800, 600)

class AddStackDialog(QDialog):
    """
    Dialog to add new stack
    """

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Инициализация диалога добавления стопки.
        
        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_file_path = ""
        self.setup_ui(parent=parent)
        self.setup_connections()

    def setup_ui(self, *, parent: QWidget):
        """Настройка пользовательского интерфейса."""
        self.setWindowTitle(_("Add CSV stack"))
        set_dialog_size(self, parent=parent, initial_size=SMALL_DIALOG_SIZE)
        # self.setMinimumSize(600, 400)
        self.setModal(True)

        # Основной layout
        layout = QVBoxLayout(self)

        # Форма для ввода данных
        form_layout = QFormLayout()

        # Поле для названия стопки
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(_("Enter stack name"))
        form_layout.addRow(_("Name:"), self.name_edit)

        # Поле для выбора файла
        file_layout = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        self.file_path_edit.setPlaceholderText(_("Select a CSV file..."))
        self.browse_button = QPushButton(_("Browse..."))
        file_layout.addWidget(self.file_path_edit)
        file_layout.addWidget(self.browse_button)
        form_layout.addRow(_("File:"), file_layout)

        layout.addLayout(form_layout)

        # Группа предпросмотра
        preview_group = QGroupBox(_("Preview"))
        preview_layout = QVBoxLayout()

        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumHeight(200)
        self.preview_text.setPlaceholderText(_("Preview of the first lines of the CSV file..."))
        preview_layout.addWidget(self.preview_text)

        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        # Кнопки управления
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.add_button = QPushButton(_("Add"))
        self.add_button.setEnabled(False)

        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        """Настройка соединений сигналов и слотов."""
        self.browse_button.clicked.connect(self.browse_file)
        self.file_path_edit.textChanged.connect(self.on_file_path_changed)
        self.name_edit.textChanged.connect(self.on_form_changed)
        self.add_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def browse_file(self):
        """Открывает диалог выбора файла."""
        file_path, _filter = QFileDialog.getOpenFileName(
            self,
            _("Select a CSV file"),
            "",
            _("CSV files (*.csv);;All files (*)")
        )

        if file_path:
            self.selected_file_path = file_path
            self.file_path_edit.setText(file_path)

            # Автоматически заполняем название на основе имени файла
            if not self.name_edit.text():
                file_name = os.path.basename(file_path)
                name_without_ext = os.path.splitext(file_name)[0]
                self.name_edit.setText(name_without_ext)

            # Показываем предпросмотр
            self.update_preview()

    def on_file_path_changed(self):
        """Обрабатывает изменение пути к файлу."""
        self.on_form_changed()

    def on_form_changed(self):
        """Проверяет, можно ли активировать кнопку добавления."""
        has_name = bool(self.name_edit.text().strip())
        has_file = bool(self.file_path_edit.text().strip())
        self.add_button.setEnabled(has_name and has_file)

    def update_preview(self):
        """Обновляет предпросмотр файла."""
        if not self.selected_file_path:
            self.preview_text.clear()
            return

        try:
            # Валидация файла
            is_valid, error_message = validate_csv_file(self.selected_file_path)
            if not is_valid:
                self.preview_text.setPlainText(_("CSV validation error: {error}").format(error=error_message))
                return

            # Получение предпросмотра
            preview_lines = read_csv_preview(
                self.selected_file_path,
                max_lines=self.stack_manager.settings.preview_lines
            )

            if preview_lines:
                self.preview_text.setPlainText("\n".join(preview_lines))
            else:
                self.preview_text.setPlainText(_("The file is empty or contains no data"))

        except Exception as e:
            self.preview_text.setPlainText(_("Error reading file: {error}").format(error=str(e)))

    def get_stack_data(self) -> Tuple[str, str]:
        """
        Возвращает данные для создания стопки.
        
        Returns:
            Кортеж (название, путь к файлу)
        """
        return self.name_edit.text().strip(), self.selected_file_path


class AddStackFromTextEditDialog(QDialog):

    def __init__(self, stack_manager: StackManager, parent: QWidget):
        """
        Инициализация диалога добавления стопки.

        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_file_path = ""
        self.setup_ui(parent)
        self.setup_connections()

    def setup_ui(self, parent: QWidget):
        """Настройка пользовательского интерфейса."""
        self.setWindowTitle(_("Enter a stack in the text field"))
        set_dialog_size(self, parent=parent, initial_size=SMALL_DIALOG_SIZE)
        self.setModal(True)

        # Основной layout
        layout = QVBoxLayout(self)

        # Форма для ввода данных
        form_layout = QFormLayout()

        # Поле для названия стопки
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(_("Enter stack name"))
        form_layout.addRow(_("Name:"), self.name_edit)
        layout.addLayout(form_layout)

        # Поле для выбора файла

        # file_layout = QHBoxLayout()
        # self.file_path_edit = QLineEdit()
        # self.file_path_edit.setReadOnly(True)
        # self.file_path_edit.setPlaceholderText("Выберите CSV файл...")
        # self.browse_button = QPushButton("Обзор...")
        # file_layout.addWidget(self.file_path_edit)
        # file_layout.addWidget(self.browse_button)
        # form_layout.addRow("Файл:", file_layout)

        # Группа предпросмотра
        input_group = QGroupBox(_("Input field"))
        input_layout = QVBoxLayout()

        self.input_text = QTextEdit()
        self.input_text.setReadOnly(False)
        # self.input_text.setMaximumHeight(200)
        self.input_text.setPlaceholderText("")
        input_layout.addWidget(self.input_text)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # Кнопки управления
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
        Получить содержимое из окна ввода .csv

        Returns:
            Содержимое TextEdit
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
        Инициализация диалога выбора стопки.
        
        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_stack_id = None
        self.setup_ui(parent=parent)
        self.setup_connections()
        self.load_stacks()

    def setup_ui(self, parent: QWidget):
        """Настройка пользовательского интерфейса."""
        self.setWindowTitle(_("Select stack to import"))
        # self.setMinimumSize(1000, 600)
        set_dialog_size(self, parent=parent, initial_size=BIG_DIALOG_SIZE)
        self.setModal(True)

        # Основной layout
        layout = QVBoxLayout(self)

        # Разделитель для списка и предпросмотра
        splitter = QSplitter()

        # Левая часть - список стопок
        left_widget = QFrame()
        left_layout = QVBoxLayout(left_widget)

        self.stacks_label = QLabel(_("Available stacks:"))
        left_layout.addWidget(self.stacks_label)

        self.stacks_list_widget = StackListWidget(self.stack_manager, self)
        left_layout.addWidget(self.stacks_list_widget)

        # Правая часть - предпросмотр
        right_widget = QFrame()
        right_layout = QVBoxLayout(right_widget)

        self.preview_label = DefaultLabel(_("Preview:"))
        right_layout.addWidget(self.preview_label)

        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        right_layout.addWidget(self.preview_text)

        # Добавляем виджеты в разделитель
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 600])

        layout.addWidget(splitter)

        # Форма для выбора колоды
        form_layout = QFormLayout()
        # self.notetype_chooser = NotetypeChooser(mw=mw, widget=self, starting_notetype_id=NotetypeId(list(mw.col.models.all_names_and_ids())[0].id))
        # self.import_form = ImportDialog(mw=mw, args=ImportArgs('smth'))  # doesnt work
        self.deck_combo = QComboBox()
        self.deck_combo.setMinimumWidth(400)
        # form_layout.addRow("Целевая колода:", self.deck_combo)
        # form_layout.addRow("blabla", self.notetype_chooser)

        # Флажок удаления после импорта
        self.delete_after_import_check = QCheckBox(_("Delete after import"))
        form_layout.addRow("", self.delete_after_import_check)

        layout.addLayout(form_layout)

        # Кнопки управления
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.import_button = QPushButton(_("Import"))
        self.import_button.setEnabled(False)

        self.cancel_button = QPushButton(_("Cancel"))

        buttons_layout.addWidget(self.import_button)
        buttons_layout.addWidget(self.cancel_button)

        layout.addLayout(buttons_layout)

    def setup_connections(self):
        """Настройка соединений сигналов и слотов."""
        SIGNALS.SIGNAL_SELECTION_CHANGED.connect(self.on_stack_selected)
        SIGNALS.SIGNAL_STACK_DELETE_REQUESTED.connect(self.on_stack_delete_requested)
        SIGNALS.SIGNAL_STACK_LIST_CHANGED.connect(self.on_delete_stack)
        self.import_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self.stacks_list_widget.stacks_list.itemDoubleClicked.connect(self.accept)

    def load_stacks(self):
        """Загружает список стопок."""
        # Загружаем список колод
        self.deck_combo.clear()
        decks = self.stack_manager.get_deck_list()
        for deck in decks:
            self.deck_combo.addItem(deck["name"], deck["id"])

        # Выбираем колоду по умолчанию из настроек
        default_deck_id = self.stack_manager.settings.target_deck_id
        for i in range(self.deck_combo.count()):
            if self.deck_combo.itemData(i) == default_deck_id:
                self.deck_combo.setCurrentIndex(i)
                break

    def on_stack_selected(self, stack_id):
        """Обрабатывает выбор стопки из списка."""
        # showInfo("test2 {stack_id}".format(stack_id=stack_id))

        self.selected_stack_id = stack_id

        # Обновляем предпросмотр
        stack = self.stack_manager.get_stack(self.selected_stack_id) if self.selected_stack_id else None
        if stack:
            self.preview_label.setText(
                _('Stack "{name}"').format(name=stack.name) + ' ' +
                _("({lines} lines)").format(lines=stack.card_count) + ' ' +
                # str(stack.added_date_date)
                stack.added_date_date.strftime("%Y-%m-%d %H:%M")
            )
            # preview_text = _("Name: {name}").format(name=stack.name) + "\n"
            # preview_text += _("File path: {path}").format(path=stack.file_path) + "\n"
            # preview_text += _("Number of cards: {count}").format(count=stack.card_count) + "\n"
            preview_text = ''
            # preview_text += _("Date added: {date}").format(date=stack.added_date) + "\n"

            if stack.last_used:
                preview_text += _("Date last used: {date}").format(date=stack.last_used) + "\n"
                preview_text += '==='

            preview_text += stack.content

            self.preview_text.setPlainText(preview_text)
            self.import_button.setEnabled(True)
        else:
            self.preview_label.set_default_text()
            self.preview_text.clear()
            self.import_button.setEnabled(False)

    def on_stack_delete_requested(self, stack_id):
        """Обрабатывает запрос на удаление стопки из контекстного меню."""
        # Устанавливаем выбранную стопку
        self.selected_stack_id = stack_id

        # Вызываем метод удаления
        # self.delete_stack()  # заменил
        if not self.selected_stack_id:
            return

        # Получаем информацию о стопке
        stack = self.stack_manager.get_stack(self.selected_stack_id)
        if not stack:
            return

        # Показываем диалог подтверждения
        reply = QMessageBox.question(
            self,
            _("Confirm deletion"),
            _("Are you sure you want to delete the stack \"{name}\"?\n\nThis action cannot be undone.").format(
                name=stack.name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Удаляем стопку
            success = self.stack_manager.remove_stack(self.selected_stack_id)
            if success:
                # Показываем сообщение об успешном удалении
                SIGNALS.SIGNAL_STACK_LIST_CHANGED.emit(self.selected_stack_id)
                QMessageBox.information(
                    self,
                    _("Deleted successfully"),
                    _("Stack \"{name}\" has been deleted successfully.").format(name=stack.name)
                )


            else:
                # Показываем сообщение об ошибке
                QMessageBox.warning(
                    self,
                    _("Deletion error"),
                    _("Failed to delete the stack \"{name}\".").format(name=stack.name)
                )

    def on_delete_stack(self):
        """When stack deleted"""
        # Обновляем список стопок
        self.load_stacks()

        # Сбрасываем выбор
        self.selected_stack_id = None
        self.preview_label.set_default_text()
        self.preview_text.clear()
        self.import_button.setEnabled(False)

    def get_selected_data(self) -> Tuple[str, int, bool]:
        """
        Возвращает данные выбранной стопки.
        
        Returns:
            Кортеж (ID стопки, ID колоды, флаг удаления после импорта)
        """
        deck_id = self.deck_combo.currentData()
        delete_after_import = self.delete_after_import_check.isChecked()
        if self.selected_stack_id is None:
            return "", deck_id, delete_after_import
        return self.selected_stack_id, deck_id, delete_after_import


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
        self.original_settings = stack_manager.settings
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
        self.deck_combo = QComboBox()
        self.deck_combo.setMinimumWidth(300)
        form_layout.addRow(_("Default deck:"), self.deck_combo)

        # Количество строк для предпросмотра
        self.preview_lines_spin = QComboBox()
        self.preview_lines_spin.setEditable(True)
        self.preview_lines_spin.addItems(["3", "5", "10", "15", "20"])
        form_layout.addRow(_("Preview lines:"), self.preview_lines_spin)

        # Флажок автоматического резервного копирования
        self.auto_backup_check = QCheckBox(_("Create backups automatically"))
        form_layout.addRow("", self.auto_backup_check)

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
        self.deck_combo.clear()
        decks = self.stack_manager.get_deck_list()
        for deck in decks:
            self.deck_combo.addItem(deck["name"], deck["id"])

        # Выбираем колоду по умолчанию
        default_deck_id = self.original_settings.target_deck_id
        for i in range(self.deck_combo.count()):
            if self.deck_combo.itemData(i) == default_deck_id:
                self.deck_combo.setCurrentIndex(i)
                break

        # Устанавливаем количество строк предпросмотра
        preview_lines = str(self.original_settings.preview_lines)
        index = self.preview_lines_spin.findText(preview_lines)
        if index >= 0:
            self.preview_lines_spin.setCurrentIndex(index)
        else:
            self.preview_lines_spin.setEditText(preview_lines)

        # Устанавливаем флажок резервного копирования
        self.auto_backup_check.setChecked(self.original_settings.auto_backup)

    def save_settings(self):
        """Сохраняет настройки."""
        try:
            # Получаем ID выбранной колоды
            deck_id = self.deck_combo.currentData()

            # Получаем количество строк предпросмотра
            try:
                if self.preview_lines_spin.currentText().isdecimal():
                    preview_lines = int(self.preview_lines_spin.currentText())
                    if preview_lines <= 0:
                        raise ValueError("Количество строк должно быть положительным")
                else:
                    preview_lines = None
            except ValueError:
                QMessageBox.warning(self, _("Error"),
                                    _("The number of preview lines must be a positive number"))
                return

            # Создаем новые настройки
            new_settings = AddonSettings(
                target_deck_id=deck_id,
                default_import_mode=self.original_settings.default_import_mode,
                preview_lines=preview_lines,
                auto_backup=self.auto_backup_check.isChecked()
            )

            # Сохраняем настройки
            if self.stack_manager.update_settings(new_settings):
                self.accept()
            else:
                QMessageBox.warning(self, _("Error"), _("Failed to save settings"))

        except Exception as e:
            QMessageBox.critical(self, _("Error"), _("Error saving settings: {error}").format(error=str(e)))
