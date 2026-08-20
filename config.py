# Model settings
MODEL_NAME        = "qwen2.5-coder:3b"
MODEL_NAME_BACKUP = "phi3.5:3.8b"  # swap-in if Qwen underperforms on PHP (§3.2)

# Token budgets — hard ceilings, not suggestions
# These come directly from the RAM budget arithmetic in Chapter 2
MAX_OUTPUT_TOKENS    = 150   # caps model response length
MAX_CONTEXT_TOKENS   = 4096  # total prompt size limit
MAX_RETRIEVED_TOKENS = 250   # max notes injected into prompt

# Ollama connection
OLLAMA_URL           = "http://127.0.0.1:11434/api/generate"

# Keep-alive — must also be set as env var before Ollama starts (Step 2)
OLLAMA_KEEP_ALIVE_MINUTES = 30

# Knowledge base
DB_PATH = "knowledge_base.db"