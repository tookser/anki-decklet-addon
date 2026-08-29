"""
Дополнение Anki "Менеджер стопок CSV" для управления и импорта CSV-файлов с карточками.
"""
import logging
import os.path
import sys

from anki.importing import Importer, Anki2Importer
from anki.importing.noteimp import NoteImporter
from anki.utils import tmpdir
from aqt.importing import ImportDialog, onImport, importFile


sys.path.extend([os.path.dirname(__file__)])

from config import Config

from logger_builder.logger_builder import get_logger

# logging.basicConfig(
#     level=logging.DEBUG,
#     format='%(asctime)s — %(filename)s:%(lineno)d — %(levelname)s: %(message)s',
#     # force=True,
# )
# logging.disable(logging.CRITICAL)
logger = get_logger("csv_stack_manager")

from typing import Callable
# Импорты из Anki
from aqt import mw
from aqt.utils import showInfo, showWarning
from aqt.qt import *
# Импорты компонентов дополнения
from csv_stack_manager import StackManager
from ui import AddStackDialog, SelectStackDialog, SettingsDialog, AddStackFromTextEditDialog
from file_adder import alert_all_decks, create_decks


def initialize_components() -> None:
    """
    Инициализация глобальных компонентов дополнения.
    """
    pass


def add_menu(name: str, func: Callable) -> None:
    """
    Добавляет пункт меню в меню Tools.
    
    Args:
        name: Название пункта меню
        func: Функция-обработчик
    """
    action = QAction(name, mw)
    qconnect(action.triggered, func)
    mw.form.menuTools.addAction(action)

def add_separator() -> None:
    """
    Добавляет разделитель в меню Tools
    """
    mw.form.menuTools.addSeparator()


def add_stack() -> None:
    """
    Открывает диалоговое окно для добавления новой стопки CSV.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning("Менеджер стопок не инициализирован")
            return

        dialog = AddStackDialog(stack_manager, mw)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, file_path = dialog.get_stack_data()

            try:
                stack = stack_manager.add_stack(name, file_path)
                showInfo(f"Стопка '{stack.name}' успешно добавлена")
            except Exception as e:
                showWarning(f"Ошибка при добавлении стопки: {e}")
                logger.error(f"Ошибка при добавлении стопки: {e}")
    except Exception as e:
        showWarning(f"Ошибка при открытии диалога добавления стопки: {e}")
        logger.error(f"Ошибка при открытии диалога добавления стопки: {e}")

def add_stack_from_window() -> None:
    """
    Открывает диалоговое окно для добавления стопки путём ввода текста
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning("Менеджер стопок не инициализирован")
            return

        dialog = AddStackFromTextEditDialog(stack_manager, mw)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = dialog.get_name()
            text = dialog.get_text()
            try:
                stack = stack_manager.add_stack_from_text(name="Колода из окна", text=text)
                showInfo(f"Стопка '{stack.name}' успешно добавлена")
            except Exception as e:
                showWarning(f"Ошибка при добавлении стопки: {e}")
                logger.error(f"Ошибка при добавлении стопки: {e}")
    except Exception as e:
        showWarning(f"Ошибка при открытии диалога добавления стопки из окна: {e}")
        logger.error(f"Ошибка при открытии диалога добавления стопки из окна: {e}")


def select_and_import_stack() -> None:
    """
    Открывает диалоговое окно для выбора и импорта стопки.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning("Менеджер стопок не инициализирован")
            return

        # Проверяем, есть ли стопки
        if not stack_manager.stacks:
            showWarning("Нет доступных стопок. Сначала добавьте стопку через меню 'Добавить стопку CSV'")
            return

        dialog = SelectStackDialog(stack_manager, mw)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            stack_id, deck_id, delete_after_import = dialog.get_selected_data()
            stack = stack_manager.get_stack(stack_id)
            temp_file_name: str = os.path.join(tmpdir(), 'temp_csv.csv')
            if stack:
                with open(temp_file_name, 'w') as f:
                    f.write(stack.content)
                    if Config().DEBUG:
                        showInfo(f"stack.content {stack.content}")
                if delete_after_import:
                    if not stack_manager.remove_stack(stack_id):
                        showInfo("Неизвестная ошибка")
            else:
                showInfo("Unknown error")

            def on_operation_did_execute(changes, handler):
                # Проверяем, были ли изменения в заметках
                if changes.note:
                    if Config().DEBUG:
                        showWarning(f"Добавлено/изменено заметок: ?")
                if changes.card:
                    if Config().DEBUG:
                        showWarning(f"Добавлено/изменено карточек: ?")

            from aqt.import_export.import_dialog import ImportDialog, CsvArgs
            from aqt.main import gui_hooks

            from aqt import gui_hooks

            try:


                gui_hooks.operation_did_execute.append(on_operation_did_execute)

                args = CsvArgs(path=temp_file_name)
                import_dialog = ImportDialog(mw, args)
                import_dialog.exec()
                # importFile(mw=mw, file=temp_file_name)
                # import_dialog = ImportDialog(mw=mw, importer=NoteImporter(mw.col, file=temp_file_name, ))
                # import_dialog.showMapping()
                # result = stack_manager.import_stack(stack_id, deck_id, delete_after_import=delete_after_import)
                #
                # if result.success:
                #     message = f"Импорт выполнен успешно:\n"
                #     message += f"Добавлено: {result.imported_count} карточек\n"
                #     if result.updated_count > 0:
                #         message += f"Обновлено: {result.updated_count} карточек\n"
                #     if result.skipped_count > 0:
                #         message += f"Пропущено: {result.skipped_count} карточек\n"
                #     if delete_after_import:
                #         message += f"Стопка удалена.\n"
                #     showInfo(message)
                # else:
                #     showWarning(f"Ошибка при импорте: {result.message}")
                #     if result.errors:
                #         logger.error(f"Ошибки импорта: {result.errors}")
            except Exception as e:
                showWarning(f"Ошибка при импорте стопки: {e}")
                logger.exception(f"Ошибка при импорте стопки: {e}", exc_info=e)
            finally:
                gui_hooks.operation_did_execute.remove(on_operation_did_execute)

    except Exception as e:
        showWarning(f"Ошибка при открытии диалога выбора стопки: {e}")
        logger.error(f"Ошибка при открытии диалога выбора стопки: {e}")


def import_random_stack() -> None:
    """
    Импортирует случайную стопку из доступных.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning("Менеджер стопок не инициализирован")
            return

        # Получаем случайную стопку
        stack = stack_manager.get_random_stack()
        if not stack:
            showWarning("Нет доступных стопок. Сначала добавьте стопку через меню 'Добавить стопку CSV'")
            return

        # Подтверждение импорта
        reply = QMessageBox.question(
            mw,
            "Импорт случайной стопки",
            f"Импортировать стопку '{stack.name}' ({stack.card_count} карточек)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = stack_manager.import_stack(stack.id)

                if result.success:
                    message = f"Импорт стопки '{stack.name}' выполнен успешно:\n"
                    message += f"Добавлено: {result.imported_count} карточек\n"
                    if result.updated_count > 0:
                        message += f"Обновлено: {result.updated_count} карточек\n"
                    if result.skipped_count > 0:
                        message += f"Пропущено: {result.skipped_count} карточек"
                    if Config().DEBUG:
                        showInfo(message)
                else:
                    showWarning(f"Ошибка при импорте: {result.message}")
                    if result.errors:
                        logger.error(f"Ошибки импорта: {result.errors}")
            except Exception as e:
                showWarning(f"Ошибка при импорте стопки: {e}")
                logger.error(f"Ошибка при импорте стопки: {e}")
    except Exception as e:
        showWarning(f"Ошибка при импорте случайной стопки: {e}")
        logger.error(f"Ошибка при импорте случайной стопки: {e}")


def add_stack_from_clipboard() -> None:
    """
    Добавляет новую стопку из содержимого буфера обмена.
    """
    logger.debug("Начало выполнения функции add_stack_from_clipboard")
    try:
        logger.debug("Попытка инициализации StackManager")
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            logger.error("StackManager не инициализирован")
            showWarning("Менеджер стопок не инициализирован")
            return

        logger.debug("StackManager успешно инициализирован, вызываем add_stack_from_clipboard")
        try:
            stack = stack_manager.add_stack_from_clipboard()
            logger.debug(f"Получена стопка из буфера обмена: name={stack.name}, id={stack.id}, card_count={stack.card_count}")
            showInfo(f"Стопка '{stack.name}' успешно добавлена\nКоличество карточек: {stack.card_count}")
            logger.info(f"Добавлена стопка из буфера обмена: {stack.name}, карточек: {stack.card_count}")
        except Exception as e:
            logger.exception(f"Исключение при добавлении стопки из буфера обмена: {e}", exc_info=True)
            showWarning(f"Ошибка при добавлении стопки из буфера обмена: {e}")
            logger.error(f"Ошибка при добавлении стопки из буфера обмена: {e}")
    except Exception as e:
        logger.exception(f"Исключение при инициализации менеджера стопок: {e}", exc_info=True)
        showWarning(f"Ошибка при инициализации менеджера стопок: {e}")
        logger.error(f"Ошибка при инициализации менеджера стопок: {e}")


def show_settings() -> None:
    """
    Открывает диалоговое окно настроек дополнения.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning("Менеджер стопок не инициализирован")
            return

        dialog = SettingsDialog(stack_manager, mw)
        dialog.exec()
    except Exception as e:
        showWarning(f"Ошибка при открытии настроек: {e}")
        logger.error(f"Ошибка при открытии настроек: {e}")


# Инициализация компонентов при загрузке дополнения
try:
    logger.info("before initialization components")
    initialize_components()
    logger.info('after initialize components')

    # Добавление пунктов меню
    add_menu("Добавить стопку из файла .csv", add_stack)
    add_menu("Добавить стопку из буфера обмена", add_stack_from_clipboard)
    add_menu("Добавить стопку из окна", add_stack_from_window)
    add_menu("Выбрать стопку для импорта", select_and_import_stack)
    add_menu("Импортировать случайную стопку", import_random_stack)
    add_menu("Настройки менеджера стопок", show_settings)

    add_separator()
    add_menu("Отладка: статистика колод", alert_all_decks)
    add_menu("Отладка: создать отладочные колоды", create_decks)

    logger.info("Менеджер стопок CSV успешно загружен")
except Exception as e:
    logger.error(f"Ошибка при загрузке менеджера стопок CSV: {e}")
    showWarning(f"Ошибка при загрузке менеджера стопок CSV: {e}")

if __name__ == '__main__':
    ...
