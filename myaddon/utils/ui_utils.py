from typing import Tuple

from aqt.qt import QGuiApplication, QWidget


def set_dialog_size(dialog: QWidget, parent: QWidget, initial_size: Tuple[int, int]) -> None:
    """Fit the initial window to the parent screen without limiting later resizing."""
    screen = parent.screen() or QGuiApplication.primaryScreen()
    if screen is None:
        dialog.resize(*initial_size)
        return

    area = screen.availableGeometry()
    width = min(initial_size[0], int(area.width() * 0.9))
    height = min(initial_size[1], int(area.height() * 0.85))
    dialog.resize(width, height)
    rect = dialog.frameGeometry()
    rect.moveCenter(parent.frameGeometry().center())
    x = max(area.left(), min(rect.left(), area.right() - rect.width() + 1))
    y = max(area.top(), min(rect.top(), area.bottom() - rect.height() + 1))
    dialog.move(x, y)
