# PRINCIPAL CLASS
class Region:
    """Model: a zone (region) grouping several cells bound by one constraint."""

    def __init__(self, name):
        self.name = name
        self.cells = []

    def add_cell(self, cell):
        self.cells.append(cell)
        cell.region = self

    def get_size(self):
        return len(self.cells)

    def is_valid(self):
        seen = []
        n = self.get_size()

        for cell in self.cells:
            value = cell.value
            if value != 0:
                if value > n or value in seen:
                    return False
                seen.append(value)
        return True
