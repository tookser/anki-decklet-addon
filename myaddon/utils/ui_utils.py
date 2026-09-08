from typing import Optional, Tuple

from aqt.qt import QGuiApplication, QWidget


def set_dialog_size(dialog,
                    parent: QWidget,
                    width: Optional[float] = 0.8, height: Optional[float] = 0.8,
                    initial_size: Tuple[int, int] = (600, 400)) -> None:
    """set screen-specific dialog size"""
    if width is None:
        width = 0.8
    if height is None:
        height = 0.8

    screen = parent.screen() or QGuiApplication.primaryScreen()


    if screen is not None:
        available = screen.availableGeometry()

        dialog.setMaximumSize(
            int(available.width() * width),
            int(available.height() * height),
        )

        dialog.resize(*initial_size)

        parent_rect = parent.frameGeometry()
        dialog_rect = dialog.frameGeometry()

        dialog_rect.moveCenter(parent_rect.center())

        dialog.move(dialog_rect.topLeft())
