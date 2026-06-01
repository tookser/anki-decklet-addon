"""all the signals"""

from aqt.qt import (
    pyqtSignal, QObject
)

class Signals(QObject):
    """global signals Singletone object"""
    _instance = None
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # cls._instance.__init__(*args, **kwargs)
        return cls._instance

    # Сигнал для уведомления об изменении выбора
    SIGNAL_SELECTION_CHANGED = pyqtSignal(object)

    # Сигнал для уведомления о запросе удаления стопки
    SIGNAL_STACK_DELETE_REQUESTED = pyqtSignal(str)

    # Signal to notify about stack list changed (added/deleted)
    SIGNAL_STACK_LIST_CHANGED = pyqtSignal(str)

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