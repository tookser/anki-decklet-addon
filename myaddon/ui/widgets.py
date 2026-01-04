"""
Переиспользуемые виджеты для дополнения Anki "Менеджер стопок CSV".
"""
import os
from typing import Optional, List, Dict, Any

from aqt.qt import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QListWidget, QListWidgetItem, QFrame, QSizePolicy, QMenu, Qt,
    QPushButton, QIcon
)

from csv_stack_manager.stack_info import StackInfo
from csv_stack_manager.stack_manager import StackManager


class StackPreviewWidget(QWidget):
    """
    Виджет для предпросмотра содержимого стопки.
    """
    
    def __init__(self, parent=None):
        """
        Инициализация виджета предпросмотра стопки.
        
        Args:
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack = None
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной layout
        layout = QVBoxLayout(self)
        
        # Заголовок
        self.title_label = QLabel("Предпросмотр стопки")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)
        
        # Информация о стопке
        self.info_label = QLabel("Выберите стопку для просмотра")
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)
        
        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)
        
        # Предпросмотр содержимого
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText("Предпросмотр содержимого стопки...")
        self.preview_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.preview_text)
    
    def set_stack(self, stack: Optional[StackInfo]):
        """
        Устанавливает стопку для предпросмотра.
        
        Args:
            stack: Информация о стопке
        """
        self.stack = stack
        
        if not stack:
            self.title_label.setText("Предпросмотр стопки")
            self.info_label.setText("Выберите стопку для просмотра")
            self.preview_text.clear()
            return
        
        # Обновляем заголовок
        self.title_label.setText(f"Предпросмотр: {stack.name}")
        
        # Формируем информацию о стопке
        info_text = f"Файл: {os.path.basename(stack.file_path)}\n"
        info_text += f"Количество карточек: {stack.card_count}\n"
        info_text += f"Дата добавления: {stack.added_date[:10]}"  # Только дата
        
        if stack.last_used:
            info_text += f"\nПоследнее использование: {stack.last_used[:10]}"
        
        self.info_label.setText(info_text)
        
        # Отображаем предпросмотр содержимого
        if stack.preview:
            self.preview_text.setPlainText(stack.preview)
        else:
            self.preview_text.setPlainText("Предпросмотр недоступен")
    
    def clear(self):
        """Очищает виджет."""
        self.set_stack(None)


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
        self.setup_ui()
        self.setup_connections()
        self.refresh_stacks()
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной layout
        layout = QVBoxLayout(self)
        
        # Заголовок с кнопкой удаления
        header_layout = QHBoxLayout()
        self.title_label = QLabel("Доступные стопки")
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
            self.delete_button.setText("Удалить")
        self.delete_button.setToolTip("Удалить выбранную стопку")
        self.delete_button.setEnabled(False)
        header_layout.addWidget(self.delete_button)
        
        layout.addLayout(header_layout)
        
        # Список стопок
        self.stacks_list = QListWidget()
        self.stacks_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.stacks_list)
        
        # Информация о количестве
        self.count_label = QLabel("Всего стопок: 0")
        self.count_label.setStyleSheet("font-style: italic; color: gray;")
        layout.addWidget(self.count_label)
    
    def setup_connections(self):
        """Настройка соединений сигналов и слотов."""
        self.stacks_list.currentItemChanged.connect(self.on_selection_changed)
        self.stacks_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.stacks_list.customContextMenuRequested.connect(self.show_context_menu)
        self.delete_button.clicked.connect(self.on_delete_button_clicked)
    
    def refresh_stacks(self):
        """Обновляет список стопок."""
        self.stacks_list.clear()
        
        stacks = self.stack_manager.stacks
        
        # Сортируем стопки по дате добавления (новые сверху)
        sorted_stacks = sorted(stacks, key=lambda s: s.added_date, reverse=True)
        
        for stack in sorted_stacks:
            # Формируем текст элемента
            item_text = stack.name
            
            # Добавляем количество карточек
            if stack.card_count:
                item_text += f" ({stack.card_count} карточек)"
            
            # Добавляем дату последнего использования
            if stack.last_used:
                # Форматируем дату
                try:
                    from datetime import datetime
                    last_used_date = datetime.fromisoformat(stack.last_used).date()
                    item_text += f"\nИспользована: {last_used_date.strftime('%d.%m.%Y')}"
                except:
                    pass
            
            # Создаем элемент списка
            item = QListWidgetItem(item_text)
            item.setData(1, stack.id)  # Сохраняем ID стопки в UserRole
            
            # Добавляем элемент в список
            self.stacks_list.addItem(item)
        
        # Обновляем счетчик
        self.count_label.setText(f"Всего стопок: {len(stacks)}")
        
        # Выбираем первый элемент, если есть, иначе деактивируем кнопку удаления
        if self.stacks_list.count() > 0:
            self.stacks_list.setCurrentRow(0)
        else:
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
            return current_item.data(1)  # Получаем ID из UserRole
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
    
    def select_stack_by_id(self, stack_id: str) -> bool:
        """
        Выбирает стопку по ID.
        
        Args:
            stack_id: ID стопки для выбора
            
        Returns:
            True если стопка была найдена и выбрана
        """
        for i in range(self.stacks_list.count()):
            item = self.stacks_list.item(i)
            if item and item.data(1) == stack_id:
                self.stacks_list.setCurrentItem(item)
                return True
        return False
    
    def on_delete_button_clicked(self):
        """Обрабатывает нажатие на кнопку удаления."""
        stack_id = self.get_selected_stack_id()
        if stack_id:
            self.stack_delete_requested.emit(stack_id)
    
    def on_selection_changed(self, current_item, previous_item):
        """Обрабатывает изменение выбора в списке."""
        if current_item:
            self.selected_stack_id = current_item.data(1)
            self.delete_button.setEnabled(True)
        else:
            self.selected_stack_id = None
            self.delete_button.setEnabled(False)
        
        # Эмитируем сигнал об изменении выбора
        self.selection_changed.emit(self.selected_stack_id)
    
    # Сигнал для уведомления об изменении выбора
    from aqt.qt import pyqtSignal
    selection_changed = pyqtSignal(object)
    
    # Сигнал для уведомления о запросе удаления стопки
    stack_delete_requested = pyqtSignal(str)
    
    def show_context_menu(self, position):
        """Показывает контекстное меню для списка стопок."""
        # Получаем элемент под курсором
        item = self.stacks_list.itemAt(position)
        if not item:
            return
        
        # Получаем ID стопки
        stack_id = item.data(1)
        if not stack_id:
            return
        
        # Создаем контекстное меню
        menu = QMenu(self)
        
        # Добавляем действие "Удалить стопку"
        delete_action = menu.addAction("Удалить стопку")
        
        # Показываем меню и получаем выбранное действие
        action = menu.exec(self.stacks_list.mapToGlobal(position))
        
        # Если выбрано действие удаления, эмитируем сигнал
        if action == delete_action:
            self.stack_delete_requested.emit(stack_id)


class StackInfoWidget(QWidget):
    """
    Виджет для отображения детальной информации о стопке.
    """
    
    def __init__(self, parent=None):
        """
        Инициализация виджета информации о стопке.
        
        Args:
            parent: Родительский виджет
        """
        super().__init__(parent)
        self.stack = None
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной layout
        layout = QVBoxLayout(self)
        
        # Заголовок
        self.title_label = QLabel("Информация о стопке")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)
        
        # Информация о стопке
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(150)
        layout.addWidget(self.info_text)
    
    def set_stack(self, stack: Optional[StackInfo]):
        """
        Устанавливает стопку для отображения информации.
        
        Args:
            stack: Информация о стопке
        """
        self.stack = stack
        
        if not stack:
            self.title_label.setText("Информация о стопке")
            self.info_text.clear()
            return
        
        # Обновляем заголовок
        self.title_label.setText(f"Информация: {stack.name}")
        
        # Формируем информацию о стопке
        info_text = f"Название: {stack.name}\n"
        info_text += f"Файл: {stack.file_path}\n"
        info_text += f"Количество карточек: {stack.card_count}\n"
        info_text += f"Дата добавления: {stack.added_date}\n"
        
        if stack.last_used:
            info_text += f"Дата последнего использования: {stack.last_used}\n"
        
        # Добавляем размер файла
        try:
            file_size = os.path.getsize(stack.file_path)
            if file_size < 1024:
                size_str = f"{file_size} байт"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.1f} КБ"
            else:
                size_str = f"{file_size / (1024 * 1024):.1f} МБ"
            
            info_text += f"Размер файла: {size_str}\n"
        except:
            pass
        
        self.info_text.setPlainText(info_text)
    
    def clear(self):
        """Очищает виджет."""
        self.set_stack(None)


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
        self.title_label = QLabel("Статистика")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)
        
        # Статистика
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(120)
        layout.addWidget(self.stats_text)
    
    def update_stats(self):
        """Обновляет статистику."""
        stacks = self.stack_manager.stacks
        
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
        stats_text = f"Всего стопок: {total_stacks}\n"
        stats_text += f"Всего карточек: {total_cards}\n"
        
        if oldest_stack:
            try:
                from datetime import datetime
                oldest_date = datetime.fromisoformat(oldest_stack.added_date).date()
                stats_text += f"Самая старая: {oldest_stack.name} ({oldest_date.strftime('%d.%m.%Y')})\n"
            except:
                stats_text += f"Самая старая: {oldest_stack.name}\n"
        
        if newest_stack:
            try:
                from datetime import datetime
                newest_date = datetime.fromisoformat(newest_stack.added_date).date()
                stats_text += f"Самая новая: {newest_stack.name} ({newest_date.strftime('%d.%m.%Y')})"
            except:
                stats_text += f"Самая новая: {newest_stack.name}"
        
        self.stats_text.setPlainText(stats_text)