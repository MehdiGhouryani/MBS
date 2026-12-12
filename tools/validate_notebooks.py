"""Validate committed research notebooks before CI execution.

This checks notebook structure and Python syntax without executing cells.
Full execution of the end-to-end notebook is a separate CI step.
"""
from __future__ import annotations

import re
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (
    ROOT / "notebooks" / "MBS_GITHUB_REPRODUCTION_RUNNER.ipynb",
    ROOT / "notebooks" / "MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb",
)
PIN_RE = re.compile(r'(?m)^\s*(?:REPO_COMMIT|PINNED_COMMIT)\s*=\s*["\']([0-9a-f]{40})["\']')


def validate_notebook(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Required notebook is missing: {path.relative_to(ROOT)}")

    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)

    cell_ids = [cell.get("id") for cell in notebook.cells]
    if any(not cell_id for cell_id in cell_ids):
        raise AssertionError(f"{path.name}: every cell must have a stable id")
    if len(cell_ids) != len(set(cell_ids)):
        raise AssertionError(f"{path.name}: duplicate cell ids found")

    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    if not code_cells:
        raise AssertionError(f"{path.name}: no Python code cells found")

    for index, cell in enumerate(code_cells, start=1):
        if cell.get("outputs"):
            raise AssertionError(f"{path.name}: committed code cell {index} contains saved outputs")
        if cell.get("execution_count") is not None:
            raise AssertionError(f"{path.name}: committed code cell {index} has an execution count")
        source = "".join(cell.get("source", []))
        if not source.strip():
            raise AssertionError(f"{path.name}: empty code cell {index}")
        compile(source, f"{path.name}:cell-{index}", "exec")

    all_source = "\n".join("".join(cell.get("source", [])) for cell in code_cells)
    match = PIN_RE.search(all_source)
    if not match:
        raise AssertionError(f"{path.name}: a 40-character source commit pin is required")

    if path.name == "MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb":
        if "RUN_SOURCE_CALIBRATED_60_70S_TRANSITION = False" not in all_source:
            raise AssertionError("The scientific transition gate must remain disabled by default.")
        if "if RUN_SOURCE_CALIBRATED_60_70S_TRANSITION:" not in all_source:
            raise AssertionError("The blocked scientific transition must fail closed.")

    print(
        f"PASS: {path.relative_to(ROOT)} — {len(notebook.cells)} cells, "
        f"{len(code_cells)} Python cells, source pin {match.group(1)[:10]}"
    )


def main() -> None:
    for path in NOTEBOOKS:
        validate_notebook(path)


if __name__ == "__main__":
    main()
