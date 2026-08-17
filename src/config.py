import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Default dataset locations to look for
DEFAULT_DATASET_PATHS = [
    r"c:\Users\hairt\Downloads\Bisoprolol_icsr_sample_1068rows.xlsx",
    str(BASE_DIR / "data" / "Bisoprolol_icsr_sample_1068rows.xlsx"),
    "Bisoprolol_icsr_sample_1068rows.xlsx"
]

# AI Provider Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower() # 'gemini', 'openai', or 'deterministic'
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", os.getenv("GOOGLE_API_KEY", ""))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Output Directory
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Prompts Directory
PROMPTS_DIR = BASE_DIR / "prompts"

# Product Metadata Defaults
PRODUCT_NAME = "Bisoprolol"
PRODUCT_INGREDIENT = "Bisoprolol Fumarate"
PRODUCT_INDICATION = "Hypertension, Heart Failure"
APPLICATION_NUMBER = "B-1"
HOLDER_NAME = "Dev Pharma Client"
REPORT_TYPE = "PADER-style Regulatory Safety-Reporting Prototype"
REGULATORY_AUTHORITY = "FDA (21 CFR 314.80)"
