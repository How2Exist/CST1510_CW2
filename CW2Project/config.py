from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DEFAULT_DATA_DIR = DATA_DIR / "default"
DB_PATH = BASE_DIR / "users.db"

DEFAULT_DATASET_NAME = "iris (default)"
DEFAULT_DATASET_URL = (
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv"
)
DEFAULT_DATASET_FILE = DEFAULT_DATA_DIR / "iris.csv"

MAX_UPLOAD_MB = 200

MIN_PASSWORD_LEN = 8
MAX_PASSWORD_BYTES = 72 

GROQ_DEFAULT_MODEL = "openai/gpt-oss-120b"
AI_MAX_HISTORY_MESSAGES = 20
AI_FULL_DATA_CELL_LIMIT = 3000
