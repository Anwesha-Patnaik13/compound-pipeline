"""Central configuration so paths and constants are never hard-coded elsewhere."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
DB_PATH = DATA_DIR / "compounds.db"
SEED_CSV = DATA_DIR / "seed_compounds.csv"
BAD_CSV = DATA_DIR / "bad_compounds.csv"
GOLDEN_DIR = ROOT / "tests" / "golden"

PUBCHEM_BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
REQUEST_TIMEOUT_S = 15
MAX_RETRIES = 3