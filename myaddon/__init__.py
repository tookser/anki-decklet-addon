

# import the main window object (mw) from aqt
from aqt import mw
# import the "show info" tool from utils.py
from aqt.utils import showInfo, qconnect
# import all of the Qt GUI library
from aqt.qt import *

from myaddon.file_adder import alert_all_decks


# We're going to add a menu item below. First we want to create a function to
# be called when the menu item is activated.

# def testFunction() -> None:
#     # get the number of cards in the current collection, which is stored in
#     # the main window
#     cardCount = mw.col.card_count()
#     # show a message box
#     showInfo("Card count: %d" % cardCount)


def add_menu(name: str, func: Callable) -> None:
    # create a new menu item, "test"
    action = QAction(name, mw)
    # set it to call testFunction when it's clicked
    qconnect(action.triggered, func)
    # and add it to the tools menu
    mw.form.menuTools.addAction(action)

# add_menu("Test: Card count", testFunction)
add_menu("Test: Show decks", alert_all_decks)