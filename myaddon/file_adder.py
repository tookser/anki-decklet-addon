from anki.collection import ImportCsvRequest
from anki.collection import Collection, Config, OpChanges, UndoStatus
from anki.decks_pb2 import DeckNameId
from aqt.utils import showInfo, qconnect

from aqt import mw
from csv_stack_manager.settings_manager import SettingsManager

# col: Collection = mw.col

path: str = "test_csv_tab.csv"
# exit(1)


# metadata = col.get_csv_metadata(path=path, delimiter=None)
# request = ImportCsvRequest(path=path, metadata=metadata)
# response = col.import_csv(request)
# print(response.log.found_notes, list(response.log.updated), list(response.log.new))

def alert_all_decks() -> None:
    """print alert with all decks using the new settings manager"""
    settings_manager = SettingsManager(mw.col)
    decks = settings_manager.get_deck_list()
    
    result = ''
    for deck in decks:
        str_ = f'{deck["name"]:30} ({deck["note_count"]} карточек) ({deck["id"]})\n'
        result += str_

    showInfo(result)
