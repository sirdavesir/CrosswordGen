from crosswordgen.core.fill_engine import FillEngine, FillConfig


def test_generate_empty_grid():
    engine = FillEngine()
    config = FillConfig(rows=5, cols=5)
    grid = engine.generate_empty_grid(config)

    assert grid.rows == 5
    assert grid.cols == 5
    assert len(grid.cells()) == 5
