"""
Дополнение Anki "Менеджер стопок CSV" для управления и импорта CSV-файлов с карточками.
"""
import os.path
import sys
from typing import Optional, List

from anki.utils import tmpdir

sys.path.extend([os.path.dirname(__file__)])

from config import Config

Config().initialize_language()
from logger_builder.logger_builder import get_logger

# logging.basicConfig(
#     level=logging.DEBUG,
#     format='%(asctime)s — %(filename)s:%(lineno)d — %(levelname)s: %(message)s',
#     # force=True,
# )
# logging.disable(logging.CRITICAL)
logger = get_logger("csv_stack_manager")

# Импорты из Anki
from aqt import mw
from aqt.utils import showInfo, showWarning
from aqt.qt import *
# Импорты компонентов дополнения
from csv_stack_manager import StackManager
from ui import AddStackDialog, ImportStackDialog, AddStackFromTextEditDialog, SettingsDialog
from debug_commands import alert_all_decks, create_decks, clean_config
from localization import _


def initialize_components() -> None:
    """
    Инициализация глобальных компонентов дополнения.
    """
    Config().mw = mw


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


def show_stack_creation_warnings(warnings: Optional[List[str]]) -> None:
    """
    Показывает предупреждения валидации, возникшие при создании стопки.
    """
    if warnings:
        showWarning(_("Warnings") + ":\n" + "\n".join(warnings))


def add_stack() -> None:
    """
    Открывает диалоговое окно для добавления новой стопки CSV.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning(_("Stack manager is not initialized"))
            return

        dialog = AddStackDialog(stack_manager, mw)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, file_path = dialog.get_stack_data()

            try:
                stack_decorated = stack_manager.add_stack(name, file_path)
                stack, warnings = stack_decorated.stack_info, stack_decorated.warnings
                showInfo(_("Stack '{name}' has been added successfully").format(name=stack.name))
                show_stack_creation_warnings(warnings)
            except Exception as e:
                showWarning(_("Error adding stack: {error}").format(error=e))
                logger.error(f"Ошибка при добавлении стопки: {e}")
    except Exception as e:
        showWarning(_("Error opening the add stack dialog: {error}").format(error=e))
        logger.error(f"Ошибка при открытии диалога добавления стопки: {e}")


def add_stack_from_window() -> None:
    """
    Открывает диалоговое окно для добавления стопки путём ввода текста
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning(_("Stack manager is not initialized"))
            return

        dialog = AddStackFromTextEditDialog(stack_manager, mw)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = dialog.get_name()
            text = dialog.get_text()
            try:
                stack_decorated = stack_manager.add_stack_from_text(name=name, text=text)
                stack, warnings = stack_decorated.stack_info, stack_decorated.warnings
                showInfo(_("Stack '{name}' has been added successfully").format(name=stack.name))
                show_stack_creation_warnings(warnings)
            except Exception as e:
                showWarning(_("Error adding stack: {error}").format(error=e))
                logger.error(f"Ошибка при добавлении стопки: {e}")
    except Exception as e:
        showWarning(_("Error opening the add stack from text input dialog: {error}").format(error=e))
        logger.error(f"Ошибка при открытии диалога добавления стопки из окна: {e}")


def select_and_import_stack() -> None:
    """
    Открывает диалоговое окно для выбора и импорта стопки.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning(_("Stack manager is not initialized"))
            return

        # Проверяем, есть ли стопки
        if not stack_manager.repository.has_stacks():
            showWarning(_("No stacks available. Add a stack first using the 'Add stack from .csv file...' menu"))
            return

        dialog = ImportStackDialog(stack_manager, mw)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            stack_id, delete_after_import = dialog.get_selected_data()
            stack = stack_manager.get_stack(stack_id)
            temp_file_name: str = os.path.join(tmpdir(), 'temp_csv.csv')
            if stack:
                with open(temp_file_name, 'w', encoding=Config().INTERNAL_ENCODING) as f:
                    f.write(stack.content)
                    if Config().DEBUG:
                        showInfo(f"stack.content {stack.content}")
                if delete_after_import:
                    if not stack_manager.repository.remove_stack(stack_id):
                        showInfo(_("Unknown error"))
            else:
                showInfo(_("Unknown error"))

            def on_operation_did_execute(changes, handler):
                # Проверяем, были ли изменения в заметках
                if changes.note:
                    if Config().DEBUG:
                        showWarning(_("Notes added/changed: ?"))
                if changes.card:
                    if Config().DEBUG:
                        showWarning(_("Cards added/changed: ?"))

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
                showWarning(_("Error importing stack: {error}").format(error=e))
                logger.exception(f"Ошибка при импорте стопки: {e}", exc_info=e)
            finally:
                gui_hooks.operation_did_execute.remove(on_operation_did_execute)

    except Exception as e:
        showWarning(_("Error opening the stack selection dialog: {error}").format(error=e))
        logger.error(f"Ошибка при открытии диалога выбора стопки: {e}")
        raise


def import_random_stack() -> None:
    """
    Импортирует случайную стопку из доступных.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning(_("Stack manager is not initialized"))
            return

        # Получаем случайную стопку
        stack = stack_manager.get_random_stack()
        if not stack:
            showWarning(_("No stacks available. Add a stack first using the 'Add stack from .csv file...' menu"))
            return

        # Подтверждение импорта
        reply = QMessageBox.question(
            mw,
            _("Import random stack"),
            _("Import stack '{name}' ({count} cards)?").format(name=stack.name, count=stack.card_count),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                raise NotImplementedError
                result = stack_manager.import_stack(stack.id)  # TODO fix ERROR

                if result.success:
                    message = _("Stack '{name}' imported successfully:").format(name=stack.name) + "\n"
                    message += _("Added: {count} cards").format(count=result.imported_count) + "\n"
                    if result.updated_count > 0:
                        message += _("Updated: {count} cards").format(count=result.updated_count) + "\n"
                    if result.skipped_count > 0:
                        message += _("Skipped: {count} cards").format(count=result.skipped_count)
                    if Config().DEBUG:
                        showInfo(message)
                else:
                    showWarning(_("Import error: {message}").format(message=result.message))
                    if result.errors:
                        logger.error(f"Ошибки импорта: {result.errors}")
            except Exception as e:
                showWarning(_("Error importing stack: {error}").format(error=e))
                logger.error(f"Error importing stack: {e}")
    except Exception as e:
        showWarning(_("Error importing random stack: {error}").format(error=e))
        logger.error(f"Error importing random stack: {e}")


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
            showWarning(_("Stack manager is not initialized"))
            return

        logger.debug("StackManager успешно инициализирован, вызываем add_stack_from_clipboard")
        try:
            stack_decorated = stack_manager.add_stack_from_clipboard()
            stack, warnings = stack_decorated.stack_info, stack_decorated.warnings
            logger.debug(
                f"Получена стопка из буфера обмена: name={stack.name}, id={stack.id}, card_count={stack.card_count}")
            showInfo(
                _("Stack '{name}' has been added successfully").format(name=stack.name)
                + "\n" + _("Number of cards: {count}").format(count=stack.card_count)
            )
            show_stack_creation_warnings(warnings)
            logger.info(f"Добавлена стопка из буфера обмена: {stack.name}, карточек: {stack.card_count}")
        except Exception as e:
            logger.exception(f"Исключение при добавлении стопки из буфера обмена: {e}", exc_info=True)
            showWarning(_("Error adding stack from clipboard: {error}").format(error=e))
            logger.error(f"Ошибка при добавлении стопки из буфера обмена: {e}")
    except Exception as e:
        logger.exception(f"Исключение при инициализации менеджера стопок: {e}", exc_info=True)
        showWarning(_("Error initializing the stack manager: {error}").format(error=e))
        logger.error(f"Ошибка при инициализации менеджера стопок: {e}")


def show_settings() -> None:
    """
    Открывает диалоговое окно настроек дополнения.
    """
    try:
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            showWarning(_("Stack manager is not initialized"))
            return

        dialog = SettingsDialog(stack_manager, mw)
        dialog.exec()
    except Exception as e:
        showWarning(_("Error opening settings: {error}").format(error=e))
        logger.error(f"Ошибка при открытии настроек: {e}")


# Инициализация компонентов при загрузке дополнения

try:
    logger.info("before initialization components")
    initialize_components()
    logger.info('after initialize components')

    if mw is not None:
        # Menu item's adding

        add_separator()
        add_menu(_("Add stack from .csv file..."), add_stack)
        add_menu(_("Add stack from clipboard"), add_stack_from_clipboard)
        add_menu(_("Add stack from text input..."), add_stack_from_window)
        add_menu(_("Import stack to deck..."), select_and_import_stack)
        add_menu(_("Import random stack to deck"), import_random_stack)
        add_menu(_("AnkiDecksUnpacker Settings..."), show_settings)

        if Config().DEBUG:  # menu items for debug mode
            add_separator()
            add_menu(_("Debug: deck stats"), alert_all_decks)
            add_menu(_("Debug: clean config"), clean_config)
            add_menu(_("Debug: create debug stacks"), create_decks)
    else:
        raise Exception("MW was not initialized")
    logger.info("Stack manager CSV load success")
except Exception as e:
    logger.error(f"Error loading the CSV stack manager: {e}")
    showWarning(_("Error loading the CSV stack manager: {error}").format(error=e))

if __name__ == '__main__':
    ...
