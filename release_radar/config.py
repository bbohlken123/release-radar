"""All settings for Release Radar live here, so you never have to hunt through code.

To change a setting, edit it here or (for the ones read with os.getenv) put it in .env.
Your API key is NOT read here: the Anthropic SDK reads ANTHROPIC_API_KEY from the
environment by itself, after load_dotenv() below copies it in from .env.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Copy the settings from .env into the environment (does nothing if .env is missing).
load_dotenv()

# --- Where data comes from -------------------------------------------------
# "mock" = read files from data/. "gong" = a future live connection (not built yet).
DATA_SOURCE = os.getenv("DATA_SOURCE", "mock")

# --- How many accounts to process --------------------------------------------
# The accounts in data/accounts.csv are already priority accounts; this caps how many
# we process per run. Lower it while testing to spend less.
TOP_N_ACCOUNTS = int(os.getenv("TOP_N_ACCOUNTS", "10"))

# --- Models -----------------------------------------------------------------
# Cheaper model for the two high-volume steps, stronger model for writing emails.
# (claude-haiku-5-5 is cheaper still; once the evals exist we can test whether it
# matches conservatively enough.)
EXTRACT_MODEL = "claude-sonnet-5-5"
MATCH_MODEL = "claude-sonnet-5-5"
DRAFT_MODEL = "claude-opus-5-5"

# Price in US dollars per 1 million tokens: (input, output). Used for the cost summary.
MODEL_PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# --- Folders and files ---------------------------------------------------------
# PROJECT_ROOT is the folder that holds data/, prompts/, etc.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
ACCOUNTS_FILE = DATA_DIR / "accounts.csv"
OPPORTUNITIES_FILE = DATA_DIR / "opportunities.csv"
RELEASES_FILE = DATA_DIR / "releases_slack_export.json"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"

PROMPTS_DIR = PROJECT_ROOT / "prompts"

# These three are created by the program and are ignored by git.
CACHE_DIR = PROJECT_ROOT / "cache"
PROFILES_CACHE_DIR = CACHE_DIR / "profiles"
PITCHED_FILE = CACHE_DIR / "pitched.json"
LOGS_DIR = PROJECT_ROOT / "logs"
USAGE_LOG_FILE = LOGS_DIR / "usage.csv"
OUTPUT_DIR = PROJECT_ROOT / "output"
REVIEW_DIR = OUTPUT_DIR / "review"
