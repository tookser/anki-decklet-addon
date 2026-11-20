"""
Debug commands
"""
from typing import List, Dict, Any

from aqt import mw
from aqt.utils import showInfo, showWarning

from csv_stack_manager import StackManager
from localization import _
from logger_builder import get_logger
from config import Config


def alert_all_decks() -> None:
    """
    Debug command: alert total number of notes
    """

    def get_deck_list() -> List[Dict[str, Any]]:
        """
        Получает список всех колод Anki.

        Returns:
            Список колод с информацией о них
        """
        decks = []
        collection = mw.col
        try:
            for deck in collection.decks.all_names_and_ids():  # type: ignore
                deck_info = {
                    "id": deck.id,
                    "name": deck.name
                }

                # Добавляем количество карточек в колоде
                try:
                    from anki.decks import DeckId
                    note_count = collection.decks.card_count(DeckId(deck.id), include_subdecks=True)  # type: ignore
                    deck_info["note_count"] = note_count
                except Exception:
                    deck_info["note_count"] = 0

                decks.append(deck_info)
        except Exception as e:
            get_logger('debug_commands').error(f"Ошибка при получении списка колод: {e}")

        return decks
    decks = get_deck_list()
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


def clean_config():
    """clean config
    [%CONFIG_KEY%]={}
    """
    mw.col.set_config(Config().CONFIG_KEY, {})
