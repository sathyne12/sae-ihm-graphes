# IMPORTS
from email import message
import os
import sys
import random
from PyQt6.QtWidgets import QApplication, QMessageBox, QFileDialog, QInputDialog
from PyQt6.QtCore import QTimer
from viewGrid import GameView
from modelGrid import Grid
import modelSave as save
try:
    from modelSolver import Solver
except ImportError:
    Solver = None

# a dictionary that links levels to a difficulty level
GRID_DIFFICULTIES = {1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 4, 7: 4, 8: 1, 9: 5}

# PRINCIPAL CLASS
class GameController:
    """Controller: links the model (Grid) and the view (GameView)."""

    def __init__(self):
        # initialises the class
        self.grid = Grid()

        self.selected_tool = "pencil"
        self.selected_cell = None
        self.history = []

        self.solution = None
        self.current_difficulty = 1
        self.lives = 0
        self.max_lives = 0
        self.hints_left = 0
        self.max_hints = 0
        self.game_over = False
        self.paused = False

        self.nickname = "Joueur"
        self.current_grid_id = None
        self.current_path = None

        self.stats_errors = 0
        self.stats_hints = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        self.elapsed_time = 0

        self.view = GameView(self)
        self.view.show()

        self.ask_nickname()

    # asks the player to enter a username that will be displayed on the leaderboard
    def ask_nickname(self):
        nickname, ok = QInputDialog.getText(
            self.view, "Bienvenue dans Néonaure", "Choisissez votre pseudo :"
        )
        if ok and nickname.strip():
            self.nickname = nickname.strip()
        else:
            self.nickname = "Joueur"

        self.view.setWindowTitle("Néonaure - {}".format(self.nickname))
        self.view.label_prompt.setText("Bonjour {}, sélectionnez une grille".format(self.nickname))
        self.view.update_resume_button(save.has_save(self.nickname))
        message = "Bonjour {} ! Sélectionnez une grille pour jouer.".format(self.nickname)
        self.view.status_bar.showMessage(message)

    # determines the difficulty level of a grid
    def _difficulty_for_id(self, identifier):
        try:
            return GRID_DIFFICULTIES.get(int(identifier), 3)
        except (ValueError, TypeError):
            return 3

    # calculates the solution to the grid
    def _compute_solution(self, full_path):
        self.solution = None
        if Solver is None:
            return
        
        try:
            solution_grid = Grid()
            solution_grid.load_from_json(full_path)
            
            if Solver(solution_grid).solve():
                self.solution = []
                for r in range(solution_grid.nb_rows):
                    row_values = []
                    for c in range(solution_grid.nb_cols):
                        valeur_case = solution_grid.board[r][c]
                        if valeur_case:
                            valeur_finale = valeur_case.value
                        else:
                            valeur_finale = 0
                        row_values.append(valeur_finale)
                    self.solution.append(row_values)
                    
        except Exception as e:
            print("Could not compute the reference solution: {}".format(e))
            self.solution = None

    # modify the selected tool
    def set_tool(self, tool_name: str):
        self.selected_tool = "pencil"
        self.selected_cell = None
        self.view.update_keypad(9)
        self.view.refresh_grid_styles()

        self.view.btn_pencil.setChecked(True)
        if self.view.scroll_area.isVisible():
            self.view.status_bar.showMessage("Outil actif : Crayon. Cliquez sur une case pour la remplir.")

    # loads a grid by its number from the JSON file
    def load_grid_by_number(self, identifier, full_path=None):
        if full_path is None:
            root_dir = os.path.dirname(os.path.abspath(__file__))
            full_path = os.path.join(root_dir, "grille{}.json".format(identifier))

        if not os.path.exists(full_path):
            message = "Fichier introuvable :\n{}".format(full_path)
            QMessageBox.critical(self.view, "Erreur", message)
            return

        self.grid.load_from_json(full_path)
        self.selected_cell = None
        self.history.clear()

        self.current_grid_id = identifier
        self.current_path = full_path

        self._compute_solution(full_path)

        self.current_difficulty = self._difficulty_for_id(identifier)
        self.game_over = False
        self.paused = False
        self.view.set_pause_state(False)
        self.max_lives = max(2, 7 - self.current_difficulty)
        self.lives = self.max_lives
        self.max_hints = self.current_difficulty + 1
        self.hints_left = self.max_hints

        self.stats_errors = 0
        self.stats_hints = 0

        self.view.home_widget.hide()
        self.view.scroll_area.show()
        self.view.toolbar_box.show()
        self.view.left_spacer.show()
        self.view.side_panel.show()
        self.view.draw_grid()
        self.view.update_keypad(9)

        self.view.update_lives(self.lives, self.max_lives)
        self.view.update_hints(self.hints_left)

        self.view.action_home.setEnabled(True)

        stars = "★" * self.current_difficulty + "☆" * (5 - self.current_difficulty)
        template = "Grille chargée : {} {} | {} vie(s) | Prêt à jouer."
        message_a_afficher = template.format(
            identifier,
            stars,
            self.lives
        )

        self.view.status_bar.showMessage(message_a_afficher)
        self.start_timer()

    # save the game in the JSON file
    def save_game(self):
        if self.current_path is None or not self.view.scroll_area.isVisible():
            self.view.status_bar.showMessage("Aucune partie en cours à sauvegarder.")
            return
        if self.game_over:
            self.view.status_bar.showMessage("La partie est terminée : rien à sauvegarder.")
            return
        values = []
        for r in range(self.grid.nb_rows):
            row_values = [] 
            for c in range(self.grid.nb_cols):
                case = self.grid.board[r][c]
                if case:
                    valeur_finale = case.value
                else:
                    valeur_finale = 0
                row_values.append(valeur_finale)
            values.append(row_values)

        state = {
            "identifier": self.current_grid_id,
            "path": self.current_path,
            "values": values,
            "time": self.elapsed_time,
            "lives": self.lives,
            "max_lives": self.max_lives,
            "hints_left": self.hints_left,
            "max_hints": self.max_hints,
            "difficulty": self.current_difficulty,
            "stats_errors": self.stats_errors,
            "stats_hints": self.stats_hints
        }

        if save.save_game(self.nickname, state):
            self.view.update_resume_button(True)
            minutes = self.elapsed_time // 60
            seconds = self.elapsed_time % 60
            template = "💾 Partie sauvegardée pour {} (temps : {:02d}:{:02d})."
            message = template.format(self.nickname, minutes, seconds)
            self.view.status_bar.showMessage(message)
        else:
            self.view.status_bar.showMessage("⚠️ Échec de la sauvegarde.")

    # resume a saved game
    def resume_game(self):
        state = save.load_game(self.nickname)
        if not state:
            self.view.status_bar.showMessage("Aucune partie sauvegardée à reprendre.")
            return

        path = state.get("path")
        if not path or not os.path.exists(path):
            QMessageBox.warning(self.view, "Sauvegarde introuvable", "Le fichier de la grille sauvegardée est introuvable.")
            return

        self.load_grid_by_number(state.get("identifier"), path)

        values = state.get("values", [])
        for r in range(min(len(values), self.grid.nb_rows)):
            for c in range(min(len(values[r]), self.grid.nb_cols)):
                cell = self.grid.board[r][c]
                if cell and not cell.is_fixed():
                    cell.set_value(values[r][c])

        self.lives = state.get("lives", self.lives)
        self.max_lives = state.get("max_lives", self.max_lives)
        self.hints_left = state.get("hints_left", self.hints_left)
        self.max_hints = state.get("max_hints", self.max_hints)
        self.current_difficulty = state.get("difficulty", self.current_difficulty)
        self.elapsed_time = state.get("time", 0)
        self.stats_errors = state.get("stats_errors", 0)
        self.stats_hints = state.get("stats_hints", 0)

        self.refresh_full_display()
        self.view.update_lives(self.lives, self.max_lives)
        self.view.update_hints(self.hints_left)
        minutes, seconds = self.elapsed_time // 60, self.elapsed_time % 60
        self.view.label_timer.setText("⏱️ {:02d}:{:02d}".format(minutes, seconds))
        self.timer.start(1000)

        self.view.status_bar.showMessage(
            "▶ Partie de {} reprise (temps : {:02d}:{:02d}, {} vie(s)).".format(self.nickname, minutes, seconds, self.lives)
        )

    # adjusts the buttons on the side panel when a cell is selected
    def handle_cell_click(self, row, col):
        if self.game_over or self.paused:
            return

        cell_model = self.grid.board[row][col]
        if cell_model is None:
            return

        if cell_model.is_fixed():
            self.selected_cell = None
            self.view.update_keypad(9)
            self.view.refresh_grid_styles()
            self.view.status_bar.showMessage("Cette case appartient au puzzle d'origine, elle ne peut pas être modifiée.")
            return

        self.selected_cell = (row, col)
        # On vérifie si la case est bien associée à une région
        if cell_model.region:
            max_size = cell_model.region.get_size()
        else:
            max_size = 9
        self.view.update_keypad(max_size)
        self.view.side_panel.show()
        self.view.refresh_grid_styles()
        message = "Case ({}, {}) sélectionnée. Entrez une valeur entre 1 et {}.".format(
            row + 1, 
            col + 1, 
            max_size
        )

        self.view.status_bar.showMessage(message)

    # moves the selection to another cell
    def move_selection(self, delta_row, delta_col):
        nb_rows = self.grid.nb_rows
        nb_cols = self.grid.nb_cols
        if nb_rows == 0 or nb_cols == 0:
            return

        if self.selected_cell is None:
            row, col = 0, 0
            cell_model = self.grid.board[row][col]
            if cell_model and not cell_model.is_fixed():
                self.handle_cell_click(row, col)
                if (row, col) in self.view.cells_ui:
                    self.view.cells_ui[(row, col)].setFocus()
                return
        else:
            row, col = self.selected_cell

        for _ in range(max(nb_rows, nb_cols) * 2 + 1):
            row = (row + delta_row) % nb_rows
            col = (col + delta_col) % nb_cols
            cell_model = self.grid.board[row][col]
            if cell_model and not cell_model.is_fixed():
                self.handle_cell_click(row, col)
                if (row, col) in self.view.cells_ui:
                    self.view.cells_ui[(row, col)].setFocus()
                return

    # enters a number entered in the selected cell after checking that it is valid
    def apply_digit(self, number):
        if self.game_over or self.paused:
            return

        if self.selected_cell is None:
            self.view.status_bar.showMessage("Sélectionnez d'abord une case avant d'entrer un chiffre.")
            return

        row, col = self.selected_cell
        cell_model = self.grid.board[row][col]

        if not (cell_model and not cell_model.is_fixed()):
            return

        if cell_model.region:
            max_size = cell_model.region.get_size()
        else:
            max_size = 9

        if number > max_size:
            message = "⚠️ Invalide : cette région ne contient que {} cases !".format(max_size)
            self.view.status_bar.showMessage(message)
            return

        if self.solution is not None:
            expected = self.solution[row][col]
            if number != expected:
                self.lose_life(number, row, col)
                return
        else:
            if not self.grid.check_neighbors(row, col, number):
                message = "⚠️ Invalide : le chiffre {} est déjà dans une case adjacente.".format(number)
                self.view.status_bar.showMessage(message)
                return
            old_value = cell_model.value
            cell_model.set_value(number)
            if cell_model.region and not cell_model.region.is_valid():
                cell_model.set_value(old_value)
                message = "⚠️ Invalide : le chiffre {} est déjà dans cette région.".format(number)
                self.view.status_bar.showMessage(message)
                self.refresh_full_display()
                return
            cell_model.set_value(old_value)

        self.history.append(("input", row, col, cell_model.value))
        cell_model.set_value(number)
        self.refresh_full_display()

        if self.check_victory():
            self.handle_victory()
        else:
            message = "Chiffre {} placé en ({}, {}).".format(number, row+1, col+1)
            self.view.status_bar.showMessage(message)

    # checks if the player has won the game
    def handle_victory(self):
        self.game_over = True
        self.stop_timer()
        save.record_best_time(self.nickname, self.current_grid_id, self.elapsed_time)

        save.record_game_stats(self.nickname, True, self.stats_hints, self.stats_errors)

        save.delete_game(self.nickname)
        self.view.update_resume_button(False)
        minutes = self.elapsed_time // 60
        seconds = self.elapsed_time % 60
        message = "Bravo {} ! Vous avez terminé la grille Neonaure en {:02d}:{:02d} !".format(
            self.nickname, 
            minutes, 
            seconds
        )

        QMessageBox.information(self.view, "Félicitations !", message)
        self.view.status_bar.showMessage("Grille terminée ! Bravo, vous avez gagné.")

    # reduces the number of lives when the player makes a mistake
    def lose_life(self, number, row, col):
        self.lives -= 1
        self.stats_errors += 1
        self.view.update_lives(self.lives, self.max_lives)

        if self.lives <= 0:
            self.game_over = True
            self.stop_timer()
            self.selected_cell = None

            save.record_game_stats(self.nickname, False, self.stats_hints, self.stats_errors)

            save.delete_game(self.nickname)
            self.view.update_resume_button(False)
            self.refresh_full_display()
            QMessageBox.critical(
                self.view,
                "Partie perdue",
                "Vous n'avez plus de vies ! La partie est terminée.\n"
                "Retournez au menu principal pour réessayer."
            )
            self.view.status_bar.showMessage("💀 Partie perdue : plus aucune vie.")
        else:
            message = "❌ Le chiffre {} n'est pas correct en ({}, {}). " \
                      "Il vous reste {} vie(s).".format(
                number, row+1, col+1, self.lives
            )

    # gives a hint to the player (reveals a random cell)
    def give_hint(self):
        if self.game_over or not self.view.scroll_area.isVisible():
            return

        if self.solution is None:
            self.view.status_bar.showMessage("Aucun indice disponible : la solution n'a pas pu être calculée.")
            return

        if self.hints_left <= 0:
            self.view.status_bar.showMessage("Vous avez utilisé tous vos indices pour cette grille.")
            return

        targets = []
        if self.selected_cell is not None:
            r, c = self.selected_cell
            cell = self.grid.board[r][c]
            if cell and not cell.is_fixed() and cell.value == 0:
                targets = [(r, c)]

        if not targets:
            for r in range(self.grid.nb_rows):
                for c in range(self.grid.nb_cols):
                    cell = self.grid.board[r][c]
                    if cell and not cell.is_fixed() and cell.value == 0:
                        targets.append((r, c))

        if not targets:
            self.view.status_bar.showMessage("Aucune case vide à remplir : la grille est déjà complète.")
            return

        row, col = random.choice(targets)
        value = self.solution[row][col]
        cell_model = self.grid.board[row][col]

        self.history.append(("input", row, col, cell_model.value))
        cell_model.set_value(value)
        self.hints_left -= 1
        self.stats_hints += 1

        self.selected_cell = (row, col)
        if cell_model.region:
            max_size = cell_model.region.get_size()
        else:
            max_size = 9
        self.view.update_keypad(max_size)
        self.refresh_full_display()
        self.view.update_hints(self.hints_left)

        if self.check_victory():
            self.handle_victory()
        else:
            message = "💡 Indice : un {} a été placé en ({}, {}). " \
                "Indices restants : {}.".format(
                value, row+1, col+1, self.hints_left
            )

    # resets the value of the selected cell
    def click_clear_button(self):
        if self.selected_cell is None:
            return
        row, col = self.selected_cell
        cell_model = self.grid.board[row][col]
        if cell_model and not cell_model.is_fixed() and cell_model.value != 0:
            self.history.append(("delete", row, col, cell_model.value))
            cell_model.set_value(0)
            self.refresh_full_display()
            self.view.status_bar.showMessage("Case effacée.")

    # undoes the player's last action
    def undo_action(self):
        if not self.history:
            self.view.status_bar.showMessage("Rien à annuler.")
            return

        action_type, row, col, old_value = self.history.pop()
        cell_model = self.grid.board[row][col]
        if cell_model:
            cell_model.set_value(old_value)
            self.selected_cell = (row, col)
            self.refresh_full_display()

            if (r := cell_model.region):
                max_size = r.get_size()
            else:
                max_size = 9
            self.view.update_keypad(max_size)
            self.view.side_panel.show()

            message = "Action annulée. Valeur précédente rétablie en ({}, {}).".format(row + 1, col + 1)
            self.view.status_bar.showMessage(message)

    # refreshes the entire display of the grid and side panel
    def refresh_full_display(self):
        self.view.reload_interface_values()
        self.view.refresh_grid_styles()

    # solves the grid automatically using the Solver class
    def solve_grid_automatically(self):
        if Solver is None:
            QMessageBox.warning(self.view, "Indisponible", "Le module Solver n'a pas pu être chargé.")
            return

        answer = QMessageBox.question(
            self.view, "Résoudre (IA)",
            "Voulez-vous que l'ordinateur résolve cette grille automatiquement ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.stop_timer()
            solver = Solver(self.grid)
            if solver.solve():
                self.selected_cell = None
                self.view.side_panel.hide()
                self.refresh_full_display()
                QMessageBox.information(self.view, "Succès", "La grille a été résolue par retour sur trace (backtracking) !")
                self.view.status_bar.showMessage("Résolution automatique terminée.")
            else:
                QMessageBox.warning(self.view, "Échec", "Aucune solution valide trouvée pour cette configuration de grille.")

    # exports the current grid to a PDF file to print it and did it on paper
    def export_to_pdf(self):
        if not self.view.scroll_area.isVisible() or self.grid.nb_rows == 0:
            self.view.status_bar.showMessage("Aucune grille à exporter.")
            return

        if self.current_grid_id:
            default_path = "Neonaure_Grille_{}.pdf".format(self.current_grid_id)
        else:
            default_path = "Neonaure_Grille.pdf"
        path, _ = QFileDialog.getSaveFileName(
            self.view, "Exporter la grille en PDF",
            default_path,
            "Fichiers PDF (*.pdf)"
        )

        if not path:
            return

        try:
            from PyQt6.QtGui import QPdfWriter, QPainter, QFont, QPen, QPageSize
            from PyQt6.QtCore import Qt

            writer = QPdfWriter(path)
            writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            writer.setResolution(300)

            painter = QPainter(writer)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            rows = self.grid.nb_rows
            cols = self.grid.nb_cols

            cell_size = min(2000 // max(cols, 1), 2500 // max(rows, 1), 200)
            total_width = cols * cell_size
            total_height = rows * cell_size

            offset_x = (writer.width() - total_width) // 2
            offset_y = (writer.height() - total_height) // 2

            painter.setFont(QFont("Arial", 28, QFont.Weight.Bold))
            painter.setPen(Qt.GlobalColor.black)
            if self.current_grid_id:
                title = "Neonaure - Grille n°{}".format(self.current_grid_id)
            else:
                title = "Neonaure"
            painter.drawText(0, offset_y - 200, writer.width(), 150, Qt.AlignmentFlag.AlignCenter, title)

            def get_region(row, col):
                if 0 <= row < rows and 0 <= col < cols:
                    cell = self.grid.board[row][col]
                    if cell is not None:
                        return cell.region
                return None

            digit_font = QFont("Arial")
            digit_font.setWeight(QFont.Weight.Bold)
            digit_font.setPixelSize(max(1, int(cell_size * 0.55)))
            painter.setFont(digit_font)

            for r in range(rows):
                for c in range(cols):
                    cell = self.grid.board[r][c]
                    if not cell:
                        continue

                    x = offset_x + c * cell_size
                    y = offset_y + r * cell_size

                    painter.setPen(QPen(Qt.GlobalColor.black, 2))
                    painter.drawRect(x, y, cell_size, cell_size)

                    if cell.is_fixed():
                        painter.drawText(x, y, cell_size, cell_size, Qt.AlignmentFlag.AlignCenter, str(cell.initial_value))

            thick_pen = QPen(Qt.GlobalColor.black, 8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(thick_pen)

            for r in range(rows):
                for c in range(cols):
                    cell = self.grid.board[r][c]
                    if not cell:
                        continue
                    current_region = cell.region

                    x = offset_x + c * cell_size
                    y = offset_y + r * cell_size

                    if r == 0 or get_region(r - 1, c) != current_region:
                        painter.drawLine(x, y, x + cell_size, y)
                    if c == 0 or get_region(r, c - 1) != current_region:
                        painter.drawLine(x, y, x, y + cell_size)
                    if r == rows - 1 or get_region(r + 1, c) != current_region:
                        painter.drawLine(x, y + cell_size, x + cell_size, y + cell_size)
                    if c == cols - 1 or get_region(r, c + 1) != current_region:
                        painter.drawLine(x + cell_size, y, x + cell_size, y + cell_size)

            painter.end()

            message = "Grille exportée en PDF avec succès !\n\nFichier : {}".format(path)
            QMessageBox.information(self.view, "Succès", message)
            message = "🖨️ PDF généré : {}".format(path)
            self.view.status_bar.showMessage(message)

        except Exception as e:
            message = "Une erreur est survenue lors de l'export en PDF :\n{}".format(e)
            QMessageBox.critical(self.view, "Erreur", message)

    # opens a file dialog to select a grid JSON file and loads it
    def action_open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self.view, "Choisir une grille", "", "Fichiers de grille (*.json)"
        )
        if file_path:
            self.load_grid_by_number("selected", file_path)

    # returns to the main menu and stops the timer
    def back_to_main_menu(self):
        self.stop_timer()
        self.paused = False
        self.view.set_pause_state(False)
        self.view.scroll_area.hide()
        self.view.side_panel.hide()
        self.view.left_spacer.hide()
        self.view.toolbar_box.hide()
        self.view.home_widget.show()
        self.view.action_home.setEnabled(False)
        self.view.update_resume_button(save.has_save(self.nickname))
        self.view.status_bar.showMessage("Sélectionnez une nouvelle grille pour jouer.")

    # toggles the pause state of the game
    def toggle_pause(self):
        if not self.view.scroll_area.isVisible() and not self.paused:
            return
        if self.game_over:
            return

        self.paused = not self.paused
        if self.paused:
            self.timer.stop()
            self.selected_cell = None
            self.view.set_pause_state(True)
            self.view.status_bar.showMessage("⏸️ Partie en pause. Le chronomètre est arrêté.")
        else:
            self.timer.start(1000)
            self.view.set_pause_state(False)
            self.refresh_full_display()
            self.view.status_bar.showMessage("▶️ Partie reprise. Bonne chance !")

    # updates the timer every second and displays it in the side panel
    def update_timer(self):
        self.elapsed_time += 1
        minutes = self.elapsed_time // 60
        seconds = self.elapsed_time % 60
        self.view.label_timer.setText("⏱️ {:02d}:{:02d}".format(minutes, seconds))

    # starts the timer
    def start_timer(self):
        self.elapsed_time = 0
        self.view.label_timer.setText("⏱️ 00:00")
        self.timer.start(1000)

    # stops the timer
    def stop_timer(self):
        self.timer.stop()

    # checks if the player has won the game by verifying that all cells are filled and valid
    def check_victory(self) -> bool:
        for r in range(self.grid.nb_rows):
            for c in range(self.grid.nb_cols):
                cell = self.grid.board[r][c]
                if cell is None:
                    continue
                if cell.value == 0:
                    return False
                if not self.grid.check_neighbors(r, c, cell.value):
                    return False

        for region in self.grid.regions:
            if not region.is_valid():
                return False

        return True

if __name__ == "__main__":
    app = QApplication(sys.argv)
    controller = GameController()
    sys.exit(app.exec())