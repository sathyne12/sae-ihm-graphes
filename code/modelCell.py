#PRINCIPAL CLASS
class Cell:
    """Model: a single cell of the grid (row, column, value)."""

    def __init__(self, row, col, value):
        self.row = row
        self.col = col
        self.value = value
        self.initial_value = value
        self.region = None

    def set_value(self, new_value):
        if self.initial_value == 0:
            self.value = new_value

    def is_fixed(self):
        return self.initial_value != 0
