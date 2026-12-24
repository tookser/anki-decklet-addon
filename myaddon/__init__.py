"""
Anki addon
"""
import time
import os.path
import sys
import typing
from typing import Optional, List

from anki.utils import tmpdir

sys.path.extend([os.path.dirname(__file__)])

from config import Config

Config().initialize_language()
from logger_builder import get_logger

# logging.basicConfig(
#     level=logging.DEBUG,
#     format='%(asctime)s — %(filename)s:%(lineno)d — %(levelname)s: %(message)s',
#     # force=True,
# )
# logging.disable(logging.CRITICAL)
logger = get_logger("csv_stack_manager")

# Imports from Anki
from aqt import mw
from aqt.utils import showInfo, showWarning, SubMenu
from aqt.qt import *
# Addon component imports
from csv_stack_manager import StackInfo, StackManager
from ui import AddStackDialog, ImportStackDialog, AddStackFromTextEditDialog, SettingsDialog
from debug_commands import alert_all_decks, create_decks, clean_config
from localization import _


def initialize_components() -> None:
    """
    Initialize global components
    """
    Config().mw = mw


def add_action(menu: QMenu, name: str, func: Callable) -> None:
    action = QAction(name, menu)
    qconnect(action.triggered, func)
    menu.addAction(action)


@typing.no_type_check  # TODO maybe fix
def setup_menu() -> None:
    menu = mw.form.menuTools.addMenu(Config.ADDON_NAME)  # type: ignore
    add_menu = menu.addMenu(_("Add stack"))  # type: ignore
    add_action(add_menu, _("Add stack from .csv file..."), add_stack)
    add_action(add_menu, _("Add stack from clipboard"), add_stack_from_clipboard)
    add_action(add_menu, _("Add stack from text input..."), add_stack_from_window)

    add_action(menu, _("Import stack to deck..."), select_and_import_stack)
    add_action(menu, _("Import random stack to deck..."), import_random_stack)

    menu.addSeparator()

    add_action(menu, _("Settings..."), show_settings)
    if Config().DEBUG:
        debug = menu.addMenu(_("Debug"))
        add_action(debug, _("Debug: deck stats"), alert_all_decks)
        add_action(debug, _("Debug: clean config"), clean_config)
        add_action(debug, _("Debug: create debug stacks"), create_decks)


def show_stack_creation_warnings(warnings: Optional[List[str]]) -> None:
    """
    Show validation warnings that occurred during stack creation.
    """
    if warnings:
        showWarning(_("Warnings") + ":\n" + "\n".join(warnings))


def add_stack() -> None:
    """
    Open a dialog for adding a new CSV stack.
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
                logger.error(f"Error adding stack: {e}")
    except Exception as e:
        showWarning(_("Error opening the add stack dialog: {error}").format(error=e))
        logger.error(f"Error opening the add stack dialog: {e}")


def add_stack_from_window() -> None:
    """
    Open a dialog for adding a stack via text input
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
                logger.error(f"Error adding stack: {e}")
    except Exception as e:
        showWarning(_("Error opening the add stack from text input dialog: {error}").format(error=e))
        logger.error(f"Error opening the add stack from text input dialog: {e}")


def _import_with_anki(manager: StackManager, stack: StackInfo, delete: bool) -> None:
    """Use Anki's mapping and deck chooser for both entry points."""
    from aqt import gui_hooks
    from aqt.import_export.import_dialog import CsvArgs, ImportDialog

    notes_changed = cards_changed = False
    logger.info("Opening Anki CSV import: stack=%s rows=%d", stack.id, stack.card_count)

    def observe(changes, handler):
        nonlocal notes_changed, cards_changed
        notes_changed |= bool(changes.note)
        cards_changed |= bool(changes.card)

    # csv_path = os.path.join(tmpdir(), f'temp-stack-{time.time()}.csv')
    # with open(csv_path, "w", encoding=Config.INTERNAL_ENCODING, newline="") as csv_file:
    #     csv_file.write(stack.content)

    dialog = ImportDialog(mw, CsvArgs(path=csv_path))
    gui_hooks.operation_did_execute.append(observe)
    try:
        dialog.exec()
    finally:
        gui_hooks.operation_did_execute.remove(observe)
    # finally:
    #     os.remove(csv_path)

    logger.info(
        "Anki CSV dialog closed: stack=%s note_changes_observed=%s card_changes_observed=%s",
        stack.id, notes_changed, cards_changed,
    )
    if not (notes_changed or cards_changed) or mw.col is not manager.col:
        logger.info("Stack retained: no changes observed or collection switched, stack=%s", stack.id)
        return

    # The global hook cannot attribute a change to this particular CSV.
    if delete and QMessageBox.question(
            mw, _("Confirm deletion"),
            _("Are you sure you want to delete the stack \"{name}\"?\n\nThis action cannot be undone.").format(
                name=stack.name
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
    ) == QMessageBox.StandardButton.Yes:
        if manager.repository.remove_stack(stack.id):
            logger.info("Deleted stack after confirmation: %s", stack.id)
        else:
            logger.warning("Stack missing at deletion: %s", stack.id)
            showWarning(_("Stack not found"))
    else:
        saved = manager.update_stack_usage(stack.id)
        logger.info("Retained stack=%s usage_saved=%s", stack.id, saved)


def select_and_import_stack() -> None:
    try:
        manager = StackManager(mw.col)
        if not manager.repository.has_stacks():
            showWarning(_("No stacks available. Add a stack first using the 'Add stack from .csv file...' menu"))
            return

        dialog = ImportStackDialog(manager, mw)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            stack_id, delete = dialog.get_selected_data()
        finally:
            dialog.deleteLater()
        stack = manager.get_stack(stack_id)
        if stack is None:
            showWarning(_("Stack not found"))
            return
        _import_with_anki(manager, stack, delete)
    except Exception as e:
        logger.exception("Selected stack import failed")
        showWarning(_("Error importing stack: {error}").format(error=e))


def import_random_stack() -> None:
    try:
        manager = StackManager(mw.col)
        stack = manager.get_random_stack()
        if stack is None:
            showWarning(_("No stacks available. Add a stack first using the 'Add stack from .csv file...' menu"))
            return

        prompt = QMessageBox(mw)
        prompt.setWindowTitle(_("Import random stack"))
        prompt.setTextFormat(Qt.TextFormat.PlainText)
        prompt.setText(_("Import stack '{name}' ({count} cards)?").format(
            name=stack.name, count=stack.card_count
        ))
        prompt.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        delete = QCheckBox(_("Delete after import"), prompt)
        prompt.setCheckBox(delete)
        if prompt.exec() == QMessageBox.StandardButton.Yes:
            _import_with_anki(manager, stack, delete.isChecked())
        prompt.deleteLater()
    except Exception as e:
        logger.exception("Random stack import failed")
        showWarning(_("Error importing random stack: {error}").format(error=e))


def add_stack_from_clipboard() -> None:
    """
    Add a new stack from the clipboard
    """
    logger.debug("Starting execution of the add_stack_from_clipboard function")
    try:
        logger.debug("Attempting to initialize StackManager")
        stack_manager = StackManager(mw.col)
        if not stack_manager:
            logger.error("StackManager is not initialized")
            showWarning(_("Stack manager is not initialized"))
            return

        logger.debug("StackManager initialized successfully, calling add_stack_from_clipboard")
        try:
            stack_decorated = stack_manager.add_stack_from_clipboard()
            stack, warnings = stack_decorated.stack_info, stack_decorated.warnings
            logger.debug(
                f"Got stack from clipboard: name={stack.name}, id={stack.id}, card_count={stack.card_count}")
            showInfo(
                _("Stack '{name}' has been added successfully").format(name=stack.name)
                + "\n" + _("Number of cards: {count}").format(count=stack.card_count)
            )
            show_stack_creation_warnings(warnings)
            logger.info(f"Stack added from clipboard: {stack.name}, cards: {stack.card_count}")
        except Exception as e:
            logger.exception(f"Error adding stack from clipboard: {e}", exc_info=True)
            showWarning(_("Error adding stack from clipboard: {error}").format(error=e))
            logger.error(f"Error adding stack from clipboard: {e}")
    except Exception as e:
        logger.exception(f"Exception initializing the stack manager: {e}", exc_info=True)
        showWarning(_("Error initializing the stack manager: {error}").format(error=e))
        logger.error(f"Exception initializing the stack manager: {e}")


def show_settings() -> None:
    """
    Open the addon settings dialog.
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
        logger.error(f"Error opening settings: {e}")


# components initialization

try:
    logger.info("before initialization components")
    initialize_components()
    logger.info('after initialize components')

    if mw is not None:
        setup_menu()
    else:
        raise Exception("MW was not initialized")
    logger.info("Stack manager CSV load success")
except Exception as e:
    logger.error(f"Error loading the CSV stack manager: {e}")
    showWarning(_("Error loading the CSV stack manager: {error}").format(error=e))

if __name__ == '__main__':
    ...
