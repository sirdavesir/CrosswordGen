from __future__ import annotations

from fastapi import FastAPI

from crosswordgen.core.fill_engine import FillEngine, FillConfig
from crosswordgen.quality.metrics import estimate_puzzle_quality


app = FastAPI(title="Crossword Generator API")


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate")
async def generate_puzzle(rows: int = 15, cols: int = 15) -> dict:
    engine = FillEngine()
    config = FillConfig(rows=rows, cols=cols)
    grid = engine.fill_grid(config, candidate_words=[])

    report = estimate_puzzle_quality(grid)

    return {
        "rows": rows,
        "cols": cols,
        "grid": grid.as_text(),
        "quality_report": {
            "grid_size": report.grid_size,
            "black_square_count": report.black_square_count,
            "estimated_average_entry_quality": report.estimated_average_entry_quality,
            "notes": report.notes,
        },
    }
