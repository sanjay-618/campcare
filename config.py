from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
COMPLAINTS_FILE = DATA_DIR / "complaints.json"
CATEGORIES_FILE = DATA_DIR / "categories.json"
