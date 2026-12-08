# PRINCIPAL CLASS
class Solver:
    """Model: solves the grid using backtracking"""

    def __init__(self, grid):
        # initialises the class
        self.grid = grid

    # recursive backtracking algorithm to solve the grid
    def solve(self, row=0, col=0):
        rows = self.grid.nb_rows
        cols = self.grid.nb_cols

        if row == rows:
            return True

        if col == cols - 1:
            next_row = row + 1
            next_col = 0
        else:
            next_row = row
            next_col = col + 1

        current_cell = self.grid.board[row][col]

        if current_cell.is_fixed():
            return self.solve(next_row, next_col)

        n = max(rows, cols)
        if current_cell.region:
            n = current_cell.region.get_size()
        
        for choice in range(1, n + 1):
            if self.grid.check_neighbors(row, col, choice):
                current_cell.set_value(choice)

                if current_cell.region.is_valid():
                    if self.solve(next_row, next_col):
                        return True

                current_cell.set_value(0)

        return False
