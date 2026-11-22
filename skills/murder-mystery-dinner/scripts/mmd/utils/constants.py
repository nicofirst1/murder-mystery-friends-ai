"""Constants used by the deterministic checks and the packager.

Trimmed from mystery-agents (MIT, Juanje Ojeda): everything about LLM providers,
LangGraph and image generation was removed, because in this skill Claude is the model.
"""

# Directory and file names are translated per language (see the "filenames" section of
# the locales); this English name is only used by tests
HOST_GUIDE_FILENAME = "host_guide.md"

# File extensions
MARKDOWN_EXT = ".md"
TEXT_EXT = ".txt"
PDF_EXT = ".pdf"
PNG_EXT = ".png"
JPG_EXT = ".jpg"

# Game ID formatting
GAME_ID_LENGTH = 8

# Directory name patterns
GAME_DIR_PREFIX = "game_"
ZIP_FILE_PREFIX = "mystery_game_"

# Default output directory
DEFAULT_OUTPUT_DIR = "./output"

# Clue generation
MIN_CLUES_PER_GAME = 5

# Language configuration
LANG_CODE_ENGLISH = "en"
DEFAULT_COUNTRY_ES = "Spain"

# Game tone (fixed - not user configurable)
GAME_TONE_DESCRIPTION = (
    "an elegant mystery with wit, balancing classic mystery elements "
    "(à la Agatha Christie) with modern cleverness (à la Knives Out)"
)
GAME_TONE_STYLE = "mystery_party"  # Short tone label for prompts

# Mock names are only used by the original's dry-run mode; kept so the vendored agents import
MOCK_WORLD_NAME = "Thornfield Manor"
MOCK_VICTIM_NAME = "Lord Reginald Thornfield"
MOCK_DETECTIVE_NAME = "Detective Inspector Morrison"
MOCK_MURDER_TIME = "10:30 PM"
MOCK_WAIT_TIME = "2 minutes"

# Retry budgets for the review loops (same as the original workflow)
MAX_WORLD_RETRIES = 2
MAX_LOGIC_RETRIES = 3
MAX_CONTENT_RETRIES = 2
PRESENCE_ATTEMPTS = 3
