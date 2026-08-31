"""
Debug commands
"""

from aqt import mw
from aqt.utils import showInfo, showWarning

from csv_stack_manager import StackManager
from csv_stack_manager.settings_manager import SettingsManager
from localization import _


def alert_all_decks() -> None:
    """
    Отладка: статистика стопок
    """
    settings_manager = SettingsManager(mw.col)
    decks = settings_manager.get_deck_list()

    result = ''
    total = 0
    for deck in decks:
        total += int(deck["note_count"])
        # str_ = f'{deck["name"]:30} ({deck["note_count"]} карточек) ({deck["id"]})\n'
        # result += str_
    result = _("{count} notes").format(count=total)

    showInfo(result)


def create_decks() -> None:
    try:
        StackManager(mw.col).add_stack_from_text(
            "Стопка из 3 карточек",
            "Cat,Кошка\n"
            "Dog,Собака\n"
            "Moggy,Кошак\n"
        )
        StackManager(mw.col).add_stack_from_text(
            "Стопка 1-карточная",
            "Lake,Озеро\n"
        )
        showInfo(_("Two test stacks created successfully!"))
    except Exception as e:
        showWarning(_("Error: {error}").format(error=e))
