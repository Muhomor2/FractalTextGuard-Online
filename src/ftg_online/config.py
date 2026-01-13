import os

# Absolute path to the offline Core analyzer (.py)
FTG_CORE_PATH = os.environ.get("FTG_CORE_PATH", "").strip()

# Core execution safety
CORE_TIMEOUT_SEC = int(os.environ.get("FTG_CORE_TIMEOUT_SEC", "60"))

# Input limits (protect RAM/CPU)
MAX_TEXT_CHARS = int(os.environ.get("FTG_MAX_TEXT_CHARS", "200000"))

# Output limit to prevent runaway stdout (JSON explosion)
MAX_STDOUT_BYTES = int(os.environ.get("FTG_MAX_STDOUT_BYTES", str(10 * 1024 * 1024)))

# Strict offline: Online layer must not do any network calls by default.
STRICT_OFFLINE = True
