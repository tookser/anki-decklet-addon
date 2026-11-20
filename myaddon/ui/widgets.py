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
#     Виджет для предпросмотра содержимого стопки.
#     """
#
#     def __init__(self, parent=None):
#         """
#         Инициализация виджета предпросмотра стопки.
#
#         Args:
#             parent: Родительский виджет
#         """
#         super().__init__(parent)
#         self.stack = None
#         self.setup_ui()
#
#     def setup_ui(self):
#         """Настройка пользовательского интерфейса."""
#         # Основной layout
#         layout = QVBoxLayout(self)
#
#         # Заголовок
#         self.title_label = QLabel(_("Stack preview"))
#         self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
#         layout.addWidget(self.title_label)
#
#         # Информация о стопке
#         self.info_label = QLabel(_("Select a stack to view"))
#         self.info_label.setWordWrap(True)
#         layout.addWidget(self.info_label)
#
#         # Разделитель
#         line = QFrame()
#         line.setFrameShape(QFrame.Shape.HLine)
#         line.setFrameShadow(QFrame.Shadow.Sunken)
#         layout.addWidget(line)
#
#         # Предпросмотр содержимого
#         self.preview_text = QTextEdit()
#         self.preview_text.setReadOnly(True)
#         self.preview_text.setPlaceholderText(_("Stack content preview..."))
#         self.preview_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
#         layout.addWidget(self.preview_text)
#
#     def set_stack(self, stack: Optional[StackInfo]):
#         """
#         Устанавливает стопку для предпросмотра.
#
#         Args:
#             stack: Информация о стопке
#         """
#         self.stack = stack
#
#         if not stack:
#             self.title_label.setText(_("Stack preview"))
#             self.info_label.setText(_("Select a stack to view"))
#             self.preview_text.clear()
#             return
#
#         # Обновляем заголовок
#         self.title_label.setText(_("Preview: {name}").format(name=stack.name))
#
#         # Формируем информацию о стопке
#         info_text = _("File: {path}").format(path=os.path.basename(stack.file_path)) + "\n"
#         info_text += _("Number of cards: {count}").format(count=stack.card_count) + "\n"
#         info_text += _("Date added: {date}").format(date=stack.added_date[:10])  # Только дата
#
#         if stack.last_used:
#             info_text += "\n" + _("Last used: {date}").format(date=stack.last_used[:10])
#
#         self.info_label.setText(info_text)
#
#         # Отображаем предпросмотр содержимого
#         if stack.preview:
#             self.preview_text.setPlainText(stack.preview)
#         else:
#             self.preview_text.setPlainText(_("Preview is not available"))
#
#     def clear(self):
#         """Очищает виджет."""
#         self.set_stack(None)


class StackListWidget(QWidget):
    """
    Виджет для отображения списка стопок.
    """

    def __init__(self, stack_manager: StackManager, parent=None):
        """
        Инициализация виджета списка стопок.
        
        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.selected_stack_id = None
        self._setup_ui()
        self._setup_connections()
        self._refresh_stacks()

    def _setup_ui(self):
        # Основной layout
        layout = QVBoxLayout(self)

        # Заголовок - текст-заголовок, кнопка удаления
        header_layout = QHBoxLayout()
        self.title_label = QLabel(_("Available stacks"))
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        header_layout.addWidget(self.title_label)

        # Добавляем кнопку удаления со значком корзины
        self.delete_button = QPushButton()
        # Пытаемся использовать стандартную иконку Qt для удаления
        try:
            from aqt.qt import QStyle
            delete_icon = self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon)  # type: ignore
            self.delete_button.setIcon(delete_icon)
        except Exception:
            # Если не удалось, используем текст
            self.delete_button.setText(_("Delete"))
        self.delete_button.setToolTip(_("Delete this stack"))
        self.delete_button.setEnabled(False)
        header_layout.addWidget(self.delete_button)

        layout.addLayout(header_layout)

        # Список стопок
        self.stacks_list = QListWidget()

        self.stacks_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.stacks_list)

        # Информация о количестве
        self.count_label = QLabel(_("Total stacks: {count}").format(count=0))
        self.count_label.setStyleSheet("font-style: italic; color: gray;")
        layout.addWidget(self.count_label)

    def _setup_connections(self):
        """Настройка соединений сигналов и слотов."""
        # self.stacks_list.currentItemChanged.connect(self.on_selection_changed)
        # necessary for absence of initial selection!
        self.stacks_list.itemSelectionChanged.connect(self.on_item_selection_changed)
        self.stacks_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.stacks_list.customContextMenuRequested.connect(self.show_context_menu)
        self.delete_button.clicked.connect(self.on_delete_button_clicked)
        SIGNALS.SIGNAL_STACK_LIST_CHANGED.connect(self._refresh_stacks)

    def _refresh_stacks(self):
        """Обновляет список стопок."""
        self.stacks_list.clear()

        stacks = self.stack_manager.repository.get_list_stacks()

        # Сортируем стопки по дате добавления (новые сверху)
        sorted_stacks = sorted(stacks, key=lambda s: s.added_date, reverse=True)

        for stack in sorted_stacks:
            # Формируем текст элемента
            item_text = stack.name

            # Добавляем количество карточек
            if stack.card_count:
                item_text += _(" ({count} cards)").format(count=stack.card_count)

            # Добавляем дату последнего использования
            if stack.last_used:
                # Форматируем дату
                try:
                    from datetime import datetime
                    last_used_date = datetime.fromisoformat(stack.last_used).date()
                    item_text += "\n" + _("Used: {date}").format(date=last_used_date.strftime('%d.%m.%Y'))
                except:
                    pass

            # Создаем элемент списка
            item = QListWidgetItem(item_text)
            item.setData(STACK_ID_ROLE, stack.id)  # Сохраняем ID стопки в UserRole

            # Добавляем элемент в список
            self.stacks_list.addItem(item)

        # Обновляем счетчик
        self.count_label.setText(_("Total stacks: {count}").format(count=len(stacks)))

        # Выбираем первый элемент, если есть, иначе деактивируем кнопку удаления
        if self.stacks_list.count() == 0:
            # Если список пуст, деактивируем кнопку удаления
            self.delete_button.setEnabled(False)

    def get_selected_stack_id(self) -> Optional[str]:
        """
        Возвращает ID выбранной стопки.
        
        Returns:
            ID выбранной стопки или None
        """
        current_item = self.stacks_list.currentItem()
        if current_item:
            return current_item.data(STACK_ID_ROLE)
        return None

    def get_selected_stack(self) -> Optional[StackInfo]:
        """
        Возвращает информацию о выбранной стопке.
        
        Returns:
            Информация о выбранной стопке или None
        """
        stack_id = self.get_selected_stack_id()
        if stack_id:
            return self.stack_manager.get_stack(stack_id)
        return None

    # def select_stack_by_id(self, stack_id: str) -> bool:
    #     """
    #     Выбирает стопку по ID.
    #
    #     Args:
    #         stack_id: ID стопки для выбора
    #
    #     Returns:
    #         True если стопка была найдена и выбрана
    #     """
    #     for i in range(self.stacks_list.count()):
    #         item = self.stacks_list.item(i)
    #         if item and item.data(STACK_ID_ROLE) == stack_id:
    #             self.stacks_list.setCurrentItem(item)
    #             return True
    #     return False

    def on_delete_button_clicked(self):
        """Обрабатывает нажатие на кнопку удаления."""
        stack_id = self.get_selected_stack_id()
        if stack_id:
            SIGNALS.SIGNAL_STACK_DELETE_REQUESTED.emit(stack_id)

    def on_item_selection_changed(self):
        """Обрабатывает изменение выбора в списке."""
        current_item = self.stacks_list.currentItem()
        if current_item:
            self.selected_stack_id = current_item.data(STACK_ID_ROLE)
            self.delete_button.setEnabled(True)
        else:
            self.selected_stack_id = None
            self.delete_button.setEnabled(False)

        # Эмитируем сигнал об изменении выбора
        SIGNALS.SIGNAL_SELECTION_CHANGED.emit(self.selected_stack_id)

    def show_context_menu(self, position):
        """Показывает контекстное меню для списка стопок."""
        # Получаем элемент под курсором
        item = self.stacks_list.itemAt(position)
        if not item:
            return

        # Получаем ID стопки
        stack_id = item.data(STACK_ID_ROLE)
        if not stack_id:
            return

        # Создаем контекстное меню
        menu = QMenu(self)

        # Добавляем действие "Удалить стопку"
        delete_action = menu.addAction(_("Delete stack"))

        # Показываем меню и получаем выбранное действие
        action = menu.exec(self.stacks_list.mapToGlobal(position))

        # Если выбрано действие удаления, эмитируем сигнал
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
#     Виджет для отображения детальной информации о стопке.
#     """
#
#     def __init__(self, parent=None):
#         """
#         Инициализация виджета информации о стопке.
#
#         Args:
#             parent: Родительский виджет
#         """
#         super().__init__(parent)
#         self.stack = None
#         self.setup_ui()
#
#     def setup_ui(self):
#         """Настройка пользовательского интерфейса."""
#         # Основной layout
#         layout = QVBoxLayout(self)
#
#         # Заголовок
#         self.title_label = QLabel(_("Stack information"))
#         self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
#         layout.addWidget(self.title_label)
#
#         # Информация о стопке
#         self.info_text = QTextEdit()
#         self.info_text.setReadOnly(True)
#         self.info_text.setMaximumHeight(150)
#         layout.addWidget(self.info_text)
#
#     def set_stack(self, stack: Optional[StackInfo]):
#         """
#         Устанавливает стопку для отображения информации.
#
#         Args:
#             stack: Информация о стопке
#         """
#         self.stack = stack
#
#         if not stack:
#             self.title_label.setText(_("Stack information"))
#             self.info_text.clear()
#             return
#
#         # Обновляем заголовок
#         self.title_label.setText(
#             _("Stack: {name}").format(name=stack.name) + " " +
#             _("({strings}) strings").format(strings=stack.card_count)  # TODO refactor
#         )
#
#         # Формируем информацию о стопке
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
#         """Очищает виджет."""
#         self.set_stack(None)


# what is it
class StackStatsWidget(QWidget):
    """
    Виджет для отображения статистики по стопкам.
    """

    def __init__(self, stack_manager: StackManager, parent=None):
        """
        Инициализация виджета статистики.
        
        Args:
            stack_manager: Менеджер стопок
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack_manager = stack_manager
        self.setup_ui()
        self.update_stats()

    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной layout
        layout = QVBoxLayout(self)

        # Заголовок
        self.title_label = QLabel(_("Statistics"))
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)

        # Статистика
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(120)
        layout.addWidget(self.stats_text)

    def update_stats(self):
        """Обновляет статистику."""
        stacks = self.stack_manager.repository.get_list_stacks()

        # Подсчитываем статистику
        total_stacks = len(stacks)
        total_cards = sum(stack.card_count for stack in stacks)

        # Находим самую старую и самую новую стопку
        oldest_stack = None
        newest_stack = None

        if stacks:
            sorted_stacks = sorted(stacks, key=lambda s: s.added_date)
            oldest_stack = sorted_stacks[0]
            newest_stack = sorted_stacks[-1]

        # Формируем текст статистики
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
