from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
VISITOR_DIR = RAW_DIR / "visitor"
HOTEL_DIR = RAW_DIR / "hotel"
SPENDING_DIR = RAW_DIR / "spending"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
TABLE_DIR = OUTPUT_DIR / "tables"
FIGURE_DIR = OUTPUT_DIR / "figures"
DOCS_DIR = PROJECT_ROOT / "docs"

VISITOR_SOURCE_URL = "https://www.dsec.gov.mo/en-US/Statistic?id=402"
HOTEL_SOURCE_URL = "https://www.dsec.gov.mo/en-US/Statistic?id=403"
DATA_RETRIEVAL_DATE = "2026-11-04"


def ensure_directories() -> None:
    for path in (OUTPUT_DIR, TABLE_DIR, FIGURE_DIR, DOCS_DIR):
        path.mkdir(parents=True, exist_ok=True)

