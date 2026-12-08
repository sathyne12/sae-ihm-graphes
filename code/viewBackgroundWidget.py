# IMPORTS
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPixmap, QPainter, QColor, QPen

# PRINCIPAL CLASS
class GridBackgroundWidget(QWidget):
    """View: background widget displaying a repeated checkered pattern (light / dark)."""

    def __init__(self, parent=None):
        # initialises the parent class
        super().__init__(parent)
        self.is_dark_mode = False
        self.pattern_pixmap = self._generate_pattern()

    # updates the theme and everything that goes with it
    def set_theme(self, is_dark_mode):
        self.is_dark_mode = is_dark_mode
        self.pattern_pixmap = self._generate_pattern()
        self.update()

    # generates a checkered pattern for the background
    def _generate_pattern(self):
        size = 128
        pixmap = QPixmap(size, size)

        if self.is_dark_mode:
            pixmap.fill(QColor("#0f172a"))
            grid_color = QColor(255, 255, 255, 12)
        else:
            pixmap.fill(QColor("#fcfdfd"))
            grid_color = QColor(15, 23, 42, 10)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(grid_color, 1))
        num_cells = 3
        cell_size = size / num_cells
        for i in range(1, num_cells):
            painter.drawLine(0, int(i * cell_size), size, int(i * cell_size))
            painter.drawLine(int(i * cell_size), 0, int(i * cell_size), size)
        painter.drawRect(0, 0, size - 1, size - 1)

        painter.end()
        return pixmap

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawTiledPixmap(self.rect(), self.pattern_pixmap)
        painter.end()