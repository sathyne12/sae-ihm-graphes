# IMPORTS
import os
import random
from PyQt6.QtWidgets import (QMainWindow, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QStatusBar, QLabel, QGroupBox, QScrollArea, QDialog, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QAction, QKeySequence
from viewInteractiveCell import InteractiveCell
from viewBackgroundWidget import GridBackgroundWidget
from viewPreviewCard import GridPreviewCard
import modelSave as save
from functools import partial

# PRINCIPAL CLASS
class GameView(QMainWindow):
    """View: main game window (home menu, grid, panels, dialogs)."""

    def __init__(self, ctrl):
        # initialises the parent class
        super().__init__()
        self.ctrl = ctrl
        self.cells_ui = {}
        self.cards = []
        self.is_dark_mode = False
        self.setWindowTitle("Néonaure")
        self.setMinimumSize(800, 750)
        self.main_widget = GridBackgroundWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)
        self.setup_menu()
        self.setup_toolbar()
        self.toolbar_box.hide()
        self.center_area = QHBoxLayout()
        self.center_area.addStretch()

        # home screen
        self.home_widget = QWidget()
        home_layout = QVBoxLayout(self.home_widget)
        home_layout.setSpacing(15)
        home_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_prompt = QLabel("Veuillez sélectionner une grille")
        self.label_prompt.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        home_layout.addWidget(self.label_prompt, alignment=Qt.AlignmentFlag.AlignCenter)

        # banner to resume a game in progress
        self.resume_banner = QWidget()
        banner_layout = QHBoxLayout(self.resume_banner)
        banner_layout.setContentsMargins(16, 10, 16, 10)
        banner_layout.setSpacing(15)
        self.label_resume = QLabel("⏳ Vous avez une partie en cours")
        self.label_resume.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        banner_layout.addWidget(self.label_resume)
        banner_layout.addStretch()
        self.btn_resume = QPushButton("▶ Reprendre ma partie")
        self.btn_resume.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_resume.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_resume.setStyleSheet("QPushButton { background-color: #ffffff; color: #15803d; border: none; border-radius: 8px; padding: 8px 18px; } QPushButton:hover { background-color: #f0fdf4; }")
        self.btn_resume.clicked.connect(self._on_resume_clicked)
        banner_layout.addWidget(self.btn_resume)
        self.resume_banner.hide()
        home_layout.addWidget(self.resume_banner)

        # home screen buttons
        menu_buttons_layout = QHBoxLayout()
        menu_buttons_layout.setSpacing(15)
        menu_buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # random button
        self.btn_random = QPushButton("🎲 Aléatoire")
        self.btn_random.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_random.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_random.setStyleSheet("QPushButton { background-color: #3b82f6; color: #ffffff; border: none; border-radius: 8px; padding: 10px 18px; } QPushButton:hover { background-color: #2563eb; }")
        self.btn_random.clicked.connect(self.action_play_random)

        # folder button
        self.btn_other_grids = QPushButton("📁 Dossier...")
        self.btn_other_grids.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_other_grids.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_other_grids.setStyleSheet("QPushButton { background-color: #64748b; color: #ffffff; border: none; border-radius: 8px; padding: 10px 18px; } QPushButton:hover { background-color: #475569; color: #ffffff; }")
        self.btn_other_grids.clicked.connect(self.ctrl.action_open_file)

        # scores button
        self.btn_scores = QPushButton("🏆 Scores")
        self.btn_scores.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_scores.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_scores.setStyleSheet("QPushButton { background-color: #eab308; color: #422006; border: none; border-radius: 8px; padding: 10px 18px; } QPushButton:hover { background-color: #ca8a04; }")
        self.btn_scores.clicked.connect(self.show_scoreboard)

        # statistics button
        self.btn_stats = QPushButton("📊 Mon profil")
        self.btn_stats.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_stats.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_stats.setStyleSheet("QPushButton { background-color: #a855f7; color: #ffffff; border: none; border-radius: 8px; padding: 10px 18px; } QPushButton:hover { background-color: #9333ea; }")
        self.btn_stats.clicked.connect(self.show_my_statistics)

        menu_buttons_layout.addWidget(self.btn_random)
        menu_buttons_layout.addWidget(self.btn_other_grids)
        menu_buttons_layout.addWidget(self.btn_scores)
        menu_buttons_layout.addWidget(self.btn_stats)
        home_layout.addLayout(menu_buttons_layout)
        home_layout.addSpacing(10)

        # choice of 9 grids
        self.grid_choice_layout = QGridLayout()
        self.grid_choice_layout.setHorizontalSpacing(15)
        self.grid_choice_layout.setVerticalSpacing(15)

        current_dir = os.path.dirname(os.path.abspath(__file__))
        grid_difficulties = {1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 4, 7: 4, 8: 1, 9: 5}
        
        # sort the grids by difficulty and then by number
        def critere_de_tri(n):
            difficulte = grid_difficulties.get(n, 3)
            return (difficulte, n)
        grid_order = sorted(range(1, 10), key=critere_de_tri)

        for position, number in enumerate(grid_order):
            json_path = os.path.join(current_dir, "grille{}.json".format(number))
            difficulty = grid_difficulties.get(number, 3)

            card = GridPreviewCard(number, json_path, difficulty, self.ctrl.load_grid_by_number, self)
            self.cards.append(card)
            row = position // 3
            col = position % 3
            self.grid_choice_layout.addWidget(card, row, col)

        home_layout.addLayout(self.grid_choice_layout)
        self.center_area.addWidget(self.home_widget)

        self.left_spacer = QWidget()
        self.left_spacer.setFixedWidth(215)
        self.left_spacer.hide()
        self.center_area.addWidget(self.left_spacer)

        # display of the current grid
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { border: none; background: transparent; }")
        self.scroll_area.viewport().setStyleSheet("background: transparent;")
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(0)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.scroll_area.setWidget(self.grid_container)
        self.scroll_area.hide()

        self.center_area.addWidget(self.scroll_area)

        # display of the pause screen
        self.label_pause = QLabel("⏸️\nPartie en pause\n\nCliquez sur « Reprendre » pour continuer")
        self.label_pause.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.label_pause.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_pause.setMinimumSize(360, 360)
        self.label_pause.hide()
        self.center_area.addWidget(self.label_pause)

        self.center_area.addSpacing(25)
        
        # side panel
        self.setup_side_panel()
        self.center_area.addWidget(self.side_panel)
        self.center_area.addStretch()

        self.main_layout.addLayout(self.center_area, stretch=1)
        self.setup_status_bar()

        self.apply_theme()

    # menu bar settings
    def setup_menu(self):
        menubar = self.menuBar()
        
        # file menu
        file_menu = menubar.addMenu("Fichier")

        self.action_home = QAction("Menu principal", self)
        self.action_home.setShortcut(QKeySequence("Ctrl+H"))
        self.action_home.triggered.connect(self.ctrl.back_to_main_menu)
        self.action_home.setEnabled(False)
        file_menu.addAction(self.action_home)

        action_open = QAction("Ouvrir un fichier .json...", self)
        action_open.setShortcut(QKeySequence("Ctrl+O"))
        action_open.triggered.connect(self.ctrl.action_open_file)
        file_menu.addAction(action_open)

        action_quit = QAction("Quitter", self)
        action_quit.setShortcut(QKeySequence("Ctrl+Q"))
        action_quit.triggered.connect(self.close)
        file_menu.addAction(action_quit)

        # view menu
        view_menu = menubar.addMenu("Affichage")
        action_theme = QAction("Basculer le thème sombre/clair", self)
        action_theme.setShortcut(QKeySequence("Ctrl+T"))
        action_theme.triggered.connect(self.toggle_theme)
        view_menu.addAction(action_theme)

    def _on_resume_clicked(self):
        """Méthode intermédiaire qui ignore les arguments du clic"""
        self.ctrl.resume_game()

    # game toolbar settings
    def setup_toolbar(self):
        self.toolbar_box = QGroupBox("Barre d'outils")
        toolbar_layout = QHBoxLayout(self.toolbar_box)
        toolbar_layout.setContentsMargins(10, 10, 10, 10)
        toolbar_layout.setSpacing(12)

        # home button
        self.btn_home = QPushButton("🏠 Menu")
        self.btn_home.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_home.clicked.connect(self.ctrl.back_to_main_menu)
        toolbar_layout.addWidget(self.btn_home)

        # pencil button (default tool)
        self.btn_pencil = QPushButton("✏️ Crayon")
        self.btn_pencil.setCheckable(True)
        self.btn_pencil.setChecked(True)
        self.btn_pencil.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pencil.clicked.connect(partial(self.ctrl.set_tool, "pencil"))
        toolbar_layout.addWidget(self.btn_pencil)

        # hint button
        self.btn_hint = QPushButton("💡 Indice")
        self.btn_hint.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_hint.clicked.connect(partial(self.ctrl.give_hint))
        toolbar_layout.addWidget(self.btn_hint)

        # solver button
        self.btn_solver = QPushButton("🤖 Résoudre (IA)")
        self.btn_solver.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_solver.clicked.connect(partial(self.ctrl.solve_grid_automatically))
        toolbar_layout.addWidget(self.btn_solver)

        # undo button
        self.btn_undo = QPushButton("↩️ Annuler")
        self.btn_undo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_undo.clicked.connect(partial(self.ctrl.undo_action))
        toolbar_layout.addWidget(self.btn_undo)

        # save button
        self.btn_save = QPushButton("💾 Sauvegarder")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(partial(self.ctrl.save_game))
        toolbar_layout.addWidget(self.btn_save)

        # export button
        self.btn_export = QPushButton("🖨️ Exporter en PDF")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export.clicked.connect(partial(self.ctrl.export_to_pdf))
        toolbar_layout.addWidget(self.btn_export)

        toolbar_layout.addStretch()

        # lives
        self.label_lives = QLabel("❤️")
        self.label_lives.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        toolbar_layout.addWidget(self.label_lives)

        # hints
        self.label_hints = QLabel("💡 0")
        self.label_hints.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        toolbar_layout.addWidget(self.label_hints)

        # timer
        self.label_timer = QLabel("⏱️ 00:00")
        self.label_timer.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        toolbar_layout.addWidget(self.label_timer)

        # pause button
        self.btn_pause = QPushButton("⏸️ Pause")
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.clicked.connect(self.ctrl.toggle_pause)
        toolbar_layout.addWidget(self.btn_pause)

        self.main_layout.insertWidget(0, self.toolbar_box)

    # configuration of the numeric keypad 
    def setup_side_panel(self):
        self.side_panel = QGroupBox("Pavé de saisie")
        self.side_panel.setFixedWidth(190)
        pad_layout = QVBoxLayout(self.side_panel)
        pad_layout.setContentsMargins(10, 15, 10, 15)
        pad_layout.setSpacing(10)

        buttons_grid = QGridLayout()
        buttons_grid.setSpacing(6)

        # dynamic display of the numbers 1 to 9
        self.keypad_buttons = []
        for i in range(1, 10):
            btn = QPushButton(str(i))
            btn.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(partial(self.ctrl.apply_digit, i))
            self.keypad_buttons.append(btn)

            r = (i - 1) // 3
            c = (i - 1) % 3
            buttons_grid.addWidget(btn, r, c)

        pad_layout.addLayout(buttons_grid)

        # clear cell button
        self.btn_clear_cell = QPushButton("❌ Effacer la case")
        self.btn_clear_cell.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_clear_cell.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear_cell.clicked.connect(partial(self.ctrl.click_clear_button))
        pad_layout.addWidget(self.btn_clear_cell)

        self.side_panel.hide()

    # status bar configuration
    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Sélectionnez une nouvelle grille pour jouer.")

    # theme control (light/dark)
    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()
        self.refresh_grid_styles()

    # theme application
    def apply_theme(self):
        self.main_widget.set_theme(self.is_dark_mode)

        for card in self.cards:
            card.set_theme(self.is_dark_mode)

        if self.is_dark_mode:
            # dark mode
            self.label_prompt.setStyleSheet("color: #f8fafc;")
            self.toolbar_box.setStyleSheet("QGroupBox { background-color: #1e293b; color: white; border: 1px solid #475569; border-radius: 8px; }")
            self.side_panel.setStyleSheet("QGroupBox { background-color: #1e293b; color: white; border: 1px solid #475569; border-radius: 8px; }")

            self.btn_home.setStyleSheet("background-color: #334155; color: white; border-radius: 4px; padding: 5px;")
            self.btn_pencil.setStyleSheet("QPushButton { background-color: #334155; color: white; border-radius: 4px; padding: 5px; } QPushButton:checked { background-color: #1e3a8a; border: 1px solid #3b82f6; }")
            self.btn_hint.setStyleSheet("QPushButton { background-color: #854d0e; color: #fef9c3; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #a16207; } QPushButton:disabled { background-color: #292524; color: #57534e; }")
            self.btn_solver.setStyleSheet("background-color: #334155; color: white; border-radius: 4px; padding: 5px;")
            self.btn_undo.setStyleSheet("background-color: #334155; color: white; border-radius: 4px; padding: 5px;")
            self.btn_save.setStyleSheet("QPushButton { background-color: #166534; color: #dcfce7; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #15803d; }")
            self.btn_export.setStyleSheet("background-color: #334155; color: white; border-radius: 4px; padding: 5px;")
            self.label_lives.setStyleSheet("color: #f87171;")
            self.label_hints.setStyleSheet("color: #facc15;")
            self.label_timer.setStyleSheet("color: #60a5fa;")
            self.btn_pause.setStyleSheet("QPushButton { background-color: #334155; color: white; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #475569; }")
            self.resume_banner.setStyleSheet("QWidget { background-color: #166534; border: 1px solid #22c55e; border-radius: 10px; }")
            self.label_resume.setStyleSheet("color: #dcfce7; background: transparent; border: none;")
            self.label_pause.setStyleSheet("color: #60a5fa; background-color: #1e293b; border: 2px dashed #475569; border-radius: 12px;")

            self.style_digit = "QPushButton { background-color: #334155; color: #60a5fa; border: 1px solid #475569; border-radius: 6px; min-height: 40px; font-weight: bold; } QPushButton:hover { background-color: #475569; }"
            self.style_digit_disabled = "QPushButton { background-color: #1e293b; color: #475569; border: 1px dashed #334155; border-radius: 6px; min-height: 40px; }"
            self.btn_clear_cell.setStyleSheet("background-color: #7f1d1d; color: white; border: 1px solid #b91c1c; border-radius: 6px; padding: 8px;")
        else:
            # light mode
            self.label_prompt.setStyleSheet("color: #0f172a;")
            self.toolbar_box.setStyleSheet("QGroupBox { background-color: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 8px; }")
            self.side_panel.setStyleSheet("QGroupBox { background-color: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 8px; }")

            self.btn_home.setStyleSheet("background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px;")
            self.btn_pencil.setStyleSheet("QPushButton { background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px; } QPushButton:checked { background-color: #dbeafe; color: #1e40af; border: 1px solid #3b82f6; }")
            self.btn_hint.setStyleSheet("QPushButton { background-color: #fef3c7; color: #92400e; border: 1px solid #fcd34d; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #fde68a; } QPushButton:disabled { background-color: #f1f5f9; color: #cbd5e1; border: 1px solid #e2e8f0; }")
            self.btn_solver.setStyleSheet("background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px;")
            self.btn_undo.setStyleSheet("background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px;")
            self.btn_save.setStyleSheet("QPushButton { background-color: #dcfce7; color: #166534; border: 1px solid #86efac; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #bbf7d0; }")
            self.btn_export.setStyleSheet("background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px;")
            self.label_lives.setStyleSheet("color: #dc2626;")
            self.label_hints.setStyleSheet("color: #b45309;")
            self.label_timer.setStyleSheet("color: #0f172a;")
            self.btn_pause.setStyleSheet("QPushButton { background-color: #f1f5f9; color: #334155; border-radius: 4px; padding: 5px; } QPushButton:hover { background-color: #e2e8f0; }")
            self.resume_banner.setStyleSheet("QWidget { background-color: #16a34a; border: 1px solid #15803d; border-radius: 10px; }")
            self.label_resume.setStyleSheet("color: #ffffff; background: transparent; border: none;")
            self.label_pause.setStyleSheet("color: #2563eb; background-color: #f8fafc; border: 2px dashed #cbd5e1; border-radius: 12px;")

            self.style_digit = "QPushButton { background-color: #f8fafc; color: #2563eb; border: 1px solid #cbd5e1; border-radius: 6px; min-height: 40px; font-weight: bold; } QPushButton:hover { background-color: #e2e8f0; }"
            self.style_digit_disabled = "QPushButton { background-color: #f1f5f9; color: #cbd5e1; border: 1px dashed #e2e8f0; border-radius: 6px; min-height: 40px; }"
            self.btn_clear_cell.setStyleSheet("background-color: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; border-radius: 6px; padding: 8px;")

    # random grid selection
    def action_play_random(self):
        num = random.randint(1, 9)
        self.ctrl.load_grid_by_number(num)

    # grid display
    def draw_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.cells_ui.clear()

        rows = self.ctrl.grid.nb_rows
        cols = self.ctrl.grid.nb_cols

        for r in range(rows):
            for c in range(cols):
                cell_ui = InteractiveCell(r, c, self.ctrl, self.grid_container)
                self.cells_ui[(r, c)] = cell_ui
                self.grid_layout.addWidget(cell_ui, r, c)

        self.reload_interface_values()
        QTimer.singleShot(0, self._finalize_grid_layout)

    def _finalize_grid_layout(self):
        self.adjust_cell_size()
        self.refresh_grid_styles()

    # calculating cell sizes based on the grid
    def adjust_cell_size(self):
        rows = self.ctrl.grid.nb_rows
        cols = self.ctrl.grid.nb_cols
        if rows == 0 or cols == 0 or not self.cells_ui:
            return

        available = self.scroll_area.viewport().size()
        available_width = max(available.width() - 16, 60)
        available_height = max(available.height() - 16, 60)

        size = min(available_width // cols, available_height // rows)
        size = max(18, min(size, 90))

        for cell_ui in self.cells_ui.values():
            cell_ui.setFixedSize(size, size)

        self._cell_size = size
        self.grid_container.adjustSize()

    # resizing the window and adjusting the grid accordingly
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.cells_ui and self.scroll_area.isVisible():
            self.adjust_cell_size()
            self.refresh_grid_styles()

    # updating the values of the cells in the interface
    def reload_interface_values(self):
        for (row, col), cell_widget in self.cells_ui.items():
            cell_model = self.ctrl.grid.board[row][col]
            if cell_model:
                if cell_model.value != 0:
                    cell_widget.setText(str(cell_model.value))
                else:
                    cell_widget.setText("")

    # control of the keys on the side keypad
    def update_keypad(self, max_size):
        for i, btn in enumerate(self.keypad_buttons, start=1):
            if i <= max_size:
                btn.setEnabled(True)
                btn.setStyleSheet(self.style_digit)
            else:
                btn.setEnabled(False)
                btn.setStyleSheet(self.style_digit_disabled)

    # display of the number of lives remaining
    def update_lives(self, lives, max_lives):
        lives = max(0, lives)
        full_hearts = "❤️" * lives
        empty_hearts = "🖤" * max(0, max_lives - lives)
        self.label_lives.setText(full_hearts + empty_hearts)

    # display of the number of hints remaining
    def update_hints(self, hints_left):
        self.label_hints.setText("💡 {}".format(hints_left))
        self.btn_hint.setEnabled(hints_left > 0)

    def update_resume_button(self, save_exists):
        self.resume_banner.setVisible(bool(save_exists))

    # the display changes depending on whether the pause is active or not
    def set_pause_state(self, paused):
        if paused:
            self.btn_pause.setText("▶️ Reprendre")
            self.scroll_area.hide()
            self.label_pause.show()
            self.side_panel.setEnabled(False)
        else:
            self.btn_pause.setText("⏸️ Pause")
            self.label_pause.hide()
            self.scroll_area.show()
            self.side_panel.setEnabled(True)

    # showing the statistics of the current player
    def show_my_statistics(self):
        stats = save.get_stats(self.ctrl.nickname)

        dialog = QDialog(self)
        dialog.setWindowTitle("📊 Statistiques de {}".format(self.ctrl.nickname))
        dialog.setMinimumSize(380, 420)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Profil de {}".format(self.ctrl.nickname))
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        if not stats:
            # case where the player has not completed any games yet
            empty = QLabel("Aucune partie terminée pour le moment.\nJouez pour débloquer vos statistiques !")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setFont(QFont("Arial", 11))
            layout.addWidget(empty)
        else:
            played = stats.get("games_played", 0)
            wins = stats.get("wins", 0)
            if played > 0:
                winrate = int((wins / played) * 100)
            else:
                winrate = 0

            stat_rows = [
                ("🎮 Parties terminées :", str(played)),
                ("🏆 Victoires :", str(wins)),
                ("💀 Défaites :", str(stats.get("losses", 0))),
                ("📈 Taux de victoire :", "{} %".format(winrate)),
                ("🔥 Série de victoires :", str(stats.get("current_win_streak", 0))),
                ("👑 Meilleure série :", str(stats.get("best_streak", 0))),
                ("💡 Indices utilisés :", str(stats.get("total_hints_used", 0))),
                ("❌ Erreurs commises :", str(stats.get("total_errors", 0)))
            ]

            stats_grid = QGridLayout()
            stats_grid.setSpacing(12)
            for row, (label_text, value) in enumerate(stat_rows):
                lbl_name = QLabel(label_text)
                lbl_name.setFont(QFont("Arial", 11))
                lbl_val = QLabel(value)
                lbl_val.setFont(QFont("Arial", 11, QFont.Weight.Bold))
                lbl_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                stats_grid.addWidget(lbl_name, row, 0)
                stats_grid.addWidget(lbl_val, row, 1)

            stats_box = QGroupBox("Résumé global")
            stats_box.setLayout(stats_grid)
            stats_box.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            if self.is_dark_mode:
                stats_box.setStyleSheet("QGroupBox { color: white; border: 1px solid #475569; border-radius: 8px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }")
            else:
                stats_box.setStyleSheet("QGroupBox { color: #0f172a; border: 1px solid #cbd5e1; border-radius: 8px; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }")

            layout.addWidget(stats_box)

        btn_close = QPushButton("Fermer")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet("QPushButton { background-color: #e2e8f0; color: #0f172a; border-radius: 6px; padding: 8px; font-weight: bold; } QPushButton:hover { background-color: #cbd5e1; }")
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)

        dialog.exec()

    # displaying the scoreboard with the best times for each grid
    def show_scoreboard(self):
        scores = save.get_all_scores()

        dialog = QDialog(self)
        dialog.setWindowTitle("🏆 Tableau des scores")
        dialog.setMinimumSize(440, 380)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Meilleurs temps par grille")
        title.setFont(QFont("Arial", 15, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        if not scores:
            empty = QLabel("Aucun score enregistré pour le moment.\nTerminez une grille pour apparaître ici !")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setFont(QFont("Arial", 11))
            layout.addWidget(empty)
        else:
            table = QTableWidget(len(scores), 3)
            table.setHorizontalHeaderLabels(["Joueur", "Grille", "Temps"])
            table.verticalHeader().setVisible(False)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
            table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            for row, (nickname, identifier, time) in enumerate(scores):
                minutes, seconds = time // 60, time % 60
                values = [str(nickname), "#{}".format(identifier), "{}:{}".format(minutes, seconds)]
                for column, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    table.setItem(row, column, item)

            layout.addWidget(table)

        btn_close = QPushButton("Fermer")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)

        dialog.exec()

    # grid styling 
    def refresh_grid_styles(self):
        rows = self.ctrl.grid.nb_rows
        cols = self.ctrl.grid.nb_cols
        if rows == 0 or cols == 0:
            return

        def get_region_name(r, c):
            if 0 <= r < rows and 0 <= c < cols:
                cell = self.ctrl.grid.board[r][c]
                if cell and cell.region:
                    return cell.region.name
                else:
                    return ""
            return ""

        # control of border thicknesses and colours
        if self.is_dark_mode:
            thick_outer, color_outer = 4, "#f8fafc"
            thick_region, color_region = 3, "#f8fafc"
            thick_inner, color_inner = 1, "#334155"
            palette = ["#1e293b", "#0f172a", "#1e3a8a", "#311042", "#064e3b", "#7c2d12", "#4c1d95", "#581c87"]
        else:
            thick_outer, color_outer = 4, "#0f172a"
            thick_region, color_region = 3, "#0f172a"
            thick_inner, color_inner = 1, "#cbd5e1"
            palette = ["#f8fafc", "#f1f5f9", "#e2e8f0", "#dbeafe", "#fce7f3", "#d1fae5", "#fef9c3", "#e0e7ff"]

        regions_trouvees = set()
        for r in range(rows):
            for c in range(cols):
                nom = get_region_name(r, c)
                if nom:
                    regions_trouvees.add(nom)
        all_regions = sorted(list(regions_trouvees))
        
        region_color_map = {}
        for i, name in enumerate(all_regions):
            color_index = i % len(palette)
            region_color_map[name] = palette[color_index]

        for r in range(rows):
            for c in range(cols):
                cell_widget = self.cells_ui.get((r, c))
                if not cell_widget:
                    continue

                cell_model = self.ctrl.grid.board[r][c]
                current_region = get_region_name(r, c)
                bg_color = region_color_map.get(current_region, palette[0])

                if self.ctrl.selected_cell == (r, c):
                    if self.is_dark_mode:
                            bg_color = "#1d4ed8"
                    else:
                        bg_color = "#93c5fd"

                if cell_model and cell_model.is_fixed():
                    if self.is_dark_mode:
                            text_color = "#ffffff"
                    else:
                        text_color = "#000000"
                    font_weight = "bold"
                else:
                    if self.is_dark_mode:
                            text_color = "#60a5fa"
                    else:
                        text_color = "#2563eb"
                    font_weight = "normal"

                if r == 0:
                    w_top = thick_outer
                    c_top = color_outer
                elif get_region_name(r - 1, c) != current_region:
                    w_top = thick_region
                    c_top = color_region
                else:
                    w_top = thick_inner
                    c_top = color_inner
                    
                if c == 0:
                    w_left = thick_outer
                    c_left = color_outer
                elif get_region_name(r, c - 1) != current_region:
                    w_left = thick_region
                    c_left = color_region
                else:
                    w_left = thick_inner
                    c_left = color_inner
    
                if r == rows - 1:
                    w_bottom = thick_outer
                    c_bottom = color_outer
                elif get_region_name(r + 1, c) != current_region:
                    w_bottom = thick_region
                    c_bottom = color_region
                else:
                    w_bottom = 0
                    c_bottom = color_inner

                if c == cols - 1:
                    w_right = thick_outer
                    c_right = color_outer
                elif get_region_name(r, c + 1) != current_region:
                    w_right = thick_region
                    c_right = color_region
                else:
                    w_right = 0
                    c_right = color_inner

                cell_size = getattr(self, "_cell_size", 65)
                font_size = max(12, int(cell_size * 0.45))
                if font_weight == "bold":
                    weight = QFont.Weight.Bold
                else:
                    weight = QFont.Weight.Normal
                cell_widget.setFont(QFont("Arial", font_size, weight))
                cell_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
                
                cell_widget.setStyleSheet("""
                    QLabel {{
                        background-color: {};
                        color: {};
                        border-style: solid;
                        border-top: {}px solid {};
                        border-left: {}px solid {};
                        border-bottom: {}px solid {};
                        border-right: {}px solid {};
                    }}
                """.format(
                    bg_color, text_color, 
                    w_top, c_top, 
                    w_left, c_left, 
                    w_bottom, c_bottom, 
                    w_right, c_right
                ))