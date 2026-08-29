from anki.collection import ImportCsvRequest
from anki.collection import Collection, OpChanges, UndoStatus
from anki.decks_pb2 import DeckNameId
from aqt.utils import showInfo, qconnect, showWarning

from aqt import mw
from csv_stack_manager.settings_manager import SettingsManager
from csv_stack_manager import StackManager


from config import Config
# col: Collection = mw.col

# path: str = "test_csv_tab.csv"
# exit(1)


# metadata = col.get_csv_metadata(path=path, delimiter=None)
# request = ImportCsvRequest(path=path, metadata=metadata)
# response = col.import_csv(request)
# print(response.log.found_notes, list(response.log.updated), list(response.log.new))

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
    result = f"{total} notes"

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
        showInfo("Две тестовых стопки созданы успешно!")
    except Exception as e:
        showWarning(f"error: {e}")