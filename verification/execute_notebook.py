from __future__ import annotations

import json
import os
import sys
import warnings
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "Team_04_Project_Final.ipynb"

notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
namespace = {"__name__": "__main__"}
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

for index, cell in enumerate(notebook["cells"]):
    if cell.get("cell_type") != "code":
        continue
    print(f"EXECUTING CELL {index}")
    source = "".join(cell.get("source", []))
    exec(compile(source, f"{NOTEBOOK.name}:cell_{index}", "exec"), namespace)

print("ALL NOTEBOOK CODE CELLS EXECUTED SUCCESSFULLY")
