from anki.collection import ImportCsvRequest
from anki.collection import Collection, Config, OpChanges, UndoStatus
from anki.decks_pb2 import DeckNameId
from aqt.utils import showInfo, qconnect

from aqt import mw
# col: Collection = mw.col

path: str = "test_csv_tab.csv"
# exit(1)


# metadata = col.get_csv_metadata(path=path, delimiter=None)
# request = ImportCsvRequest(path=path, metadata=metadata)
# response = col.import_csv(request)
# print(response.log.found_notes, list(response.log.updated), list(response.log.new))

def alert_all_decks() -> None:
    col: Collection = mw.col

    """print alert with all decks"""
    deck: DeckNameId
    result = ''
    for deck in col.decks.all_names_and_ids():
        str_ = f'{deck.id} : {deck.name:30}\n'
        result += str_

    showInfo(result)
