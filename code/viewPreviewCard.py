# IMPORTS
import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from functools import partial

# PRINCIPAL CLASS
class GridPreviewCard(QWidget):
    """View: clickable preview card for a grid (image, stars, title)."""

    def __init__(self, number, json_path, difficulty, on_click_callback, parent=None):
        # initialises the parent class
        super().__init__(parent)
        self.number = number
        self.json_path = json_path
        self.callback = on_click_callback
        self.setFixedWidth(130)
        self.setMinimumHeight(200)
        self.btn_bg = QPushButton(self)
        self.btn_bg.setMinimumSize(130, 200)
        self.btn_bg.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_bg.clicked.connect(partial(self.callback, self.number, self.json_path))
        card_layout = QVBoxLayout(self)
        card_layout.setContentsMargins(10, 10, 10, 10)
        card_layout.setSpacing(5)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # grid display
        self.label_image = QLabel()
        self.label_image.setFixedSize(80, 80)
        self.label_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.image_path = os.path.join(current_dir, "grille{}.png".format(number))
        card_layout.addWidget(self.label_image, alignment=Qt.AlignmentFlag.AlignCenter)

        # display of the difficulty level for each grid (determined by the number of pre-filled cells, the format and the number of patterns)
        full_stars = "★" * difficulty
        empty_stars = "☆" * (5 - difficulty)
        html_stars = "<span style='color: #eab308;'>{}</span><span style='color: #94a3b8;'>{}</span>"
        self.label_stars = QLabel(html_stars.format(full_stars, empty_stars))
        self.label_stars.setFont(QFont("Arial", 14))
        self.label_stars.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_stars.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        card_layout.addWidget(self.label_stars, alignment=Qt.AlignmentFlag.AlignCenter)

        # display of the title of each grid
        self.label_title = QLabel("Grille n°{}".format(number))
        self.label_title.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        card_layout.addWidget(self.label_title, alignment=Qt.AlignmentFlag.AlignCenter)

        self.btn_bg.lower()

    # theme control (light/dark)
    def set_theme(self, is_dark_mode):
        if is_dark_mode:
            # dark mode
            self.btn_bg.setStyleSheet("""
                QPushButton { background-color: #1e293b; border: 1px solid #475569; border-radius: 12px; }
                QPushButton:hover { background-color: #334155; border-color: #60a5fa; }
            """)
            self.label_title.setStyleSheet("color: #f8fafc; background: transparent;")
            if os.path.exists(self.image_path):
                pixmap = QPixmap(self.image_path)
                self.label_image.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.label_image.setStyleSheet("border: 1px solid #475569; border-radius: 8px; background-color: #0f172a;")
            else:
                self.label_image.setText("Pas d'image")
                self.label_image.setStyleSheet("background-color: #0ea5e9; color: white; border-radius: 8px; border: 1px solid #475569; font-size: 10px;")
        else:
            # light mode
            self.btn_bg.setStyleSheet("""
                QPushButton { background-color: #ffffff; border: 1px solid #cbd5e1; border-radius: 12px; }
                QPushButton:hover { background-color: #f8fafc; border-color: #3b82f6; }
            """)
            self.label_title.setStyleSheet("color: #0f172a; background: transparent;")
            if os.path.exists(self.image_path):
                pixmap = QPixmap(self.image_path)
                self.label_image.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.label_image.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 8px; background-color: #ffffff;")
            else:
                self.label_image.setText("Pas d'image")
                self.label_image.setStyleSheet("background-color: #38bdf8; color: white; border-radius: 8px; border: 1px solid #cbd5e1; font-size: 10px;")

        self.btn_bg.lower()

    # resize the buttons
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.btn_bg.resize(self.width(), self.height())
        self.btn_bg.lower()
