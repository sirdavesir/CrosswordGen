from crosswordgen.core.grid import Grid


def test_grid_initialization():
    grid = Grid(3, 3)
    assert grid.rows == 3
    assert grid.cols == 3
    assert len(grid.cells()) == 3
    assert len(grid.cells()[0]) == 3


def test_set_and_get_letter():
    grid = Grid(2, 2)
    grid.set_letter(0, 0, "a")
    assert grid.get_letter(0, 0) == "A"


def test_set_black_cell():
    grid = Grid(2, 2)
    grid.set_black(0, 1)
    assert grid.cells()[0][1].is_black
    assert grid.get_letter(0, 1) is None
