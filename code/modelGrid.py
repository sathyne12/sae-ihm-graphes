# IMPORTS
import json
from modelCell import Cell
from modelRegion import Region

# PRINCIPAL CLASS
class Grid:
    """Model: the full grid, made of cells grouped into regions."""

    def __init__(self):
        # initialises the class
        self.nb_rows = 0
        self.nb_cols = 0
        self.board = []
        self.regions = []

    def load_from_json(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            max_col = 0
            max_row = 0
            for coords_list in data.values():
                for cell_info in coords_list:
                    if cell_info[0] > max_col:
                        max_col = cell_info[0]
                    if cell_info[1] > max_row:
                        max_row = cell_info[1]

            self.nb_cols = max_col + 1
            self.nb_rows = max_row + 1

            self.board = []
            for _ in range(self.nb_rows):
                row = []
                for _ in range(self.nb_cols):
                    row.append(None)
                self.board.append(row)
            self.regions = []

            for region_name, coords_list in data.items():
                new_region = Region(region_name)

                for cell_info in coords_list:
                    col = cell_info[0]
                    row = cell_info[1]
                    value = cell_info[2]

                    new_cell = Cell(row, col, value)
                    self.board[row][col] = new_cell
                    new_region.add_cell(new_cell)

                self.regions.append(new_region)
        except Exception as e:
            print("Error while loading: {}".format(e))

    def check_neighbors(self, row, col, value):
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue

                neighbor_row = row + i
                neighbor_col = col + j

                if 0 <= neighbor_row < self.nb_rows and 0 <= neighbor_col < self.nb_cols:
                    neighbor_cell = self.board[neighbor_row][neighbor_col]
                    if neighbor_cell is not None and neighbor_cell.value == value:
                        return False
        return True
