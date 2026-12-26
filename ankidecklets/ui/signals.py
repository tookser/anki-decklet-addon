"""all the signals"""
from functools import cache

from aqt.qt import (
    pyqtSignal, QObject
)

class _Signals(QObject):
    """global signals Singletone object"""
    # Signal to notify about selection change
    SIGNAL_SELECTION_CHANGED = pyqtSignal(object)
    # Signal to notify about a stack deletion request
    SIGNAL_STACK_DELETE_REQUESTED = pyqtSignal(str)
    # Signal to notify about stack list changed (added/deleted)
    SIGNAL_STACK_LIST_CHANGED = pyqtSignal(str)

# bugfix for Anki 2026.11
@cache
def signals():
    return _Signals()

    # def __init__(self, parent=None):
    #     super().__init__(parent=parent)

# def main():
#     a = Signals()
#     b = Signals()
#     assert a is b
#     print('ok')
#
# if '__main__' == __name__:
#     main()