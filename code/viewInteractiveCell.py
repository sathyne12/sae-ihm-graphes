# IMPORTS
from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt

# PRINCIPAL CLASS
class InteractiveCell(QLabel):
    """View: clickable grid cell, handles mouse clicks and keyboard input."""

    def __init__(self, row, col, ctrl, parent=None):
        # initialises the parent class
        super().__init__(parent)
        self.row = row
        self.col = col
        self.ctrl = ctrl
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    # mouse click control
    def mousePressEvent(self, event):
        self.ctrl.handle_cell_click(self.row, self.col)
        self.setFocus()
        event.accept()

    # keyboard key control
    def keyPressEvent(self, event):
        key = event.key()
        text = event.text()

        # move using the arrow keys
        if key == Qt.Key.Key_Up:
            self.ctrl.move_selection(-1, 0)
            event.accept()
        elif key == Qt.Key.Key_Down:
            self.ctrl.move_selection(1, 0)
            event.accept()
        elif key == Qt.Key.Key_Left:
            self.ctrl.move_selection(0, -1)
            event.accept()
        elif key == Qt.Key.Key_Right:
            self.ctrl.move_selection(0, 1)
            event.accept()

        # entering a number
        elif text.isdigit() and 1 <= int(text) <= 9:
            self.ctrl.apply_digit(int(text))
            event.accept()

        # clear the contents of a cell
        elif key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self.ctrl.click_clear_button()
            event.accept()

        # other unsupported keys
        else:
            super().keyPressEvent(event)