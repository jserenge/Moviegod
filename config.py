# MovieGod Configuration File

# Ollama Settings
OLLAMA_HOST = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"
CHAT_MODEL = "deepseek-r1:latest"

# ChromaDB Settings
CHROMA_DB_PATH = "data/chroma_db"
COLLECTION_NAME = "movies"

# Scraping Settings
MAX_MOVIES_PER_SOURCE = 50
SCRAPING_DELAY = 0.5

# Recommendation Settings
DEFAULT_RECOMMENDATIONS = 5
MAX_RECOMMENDATIONS = 10
SIMILARITY_THRESHOLD = 0.1

# Streamlit Settings
STREAMLIT_PORT = 8501
STREAMLIT_THEME = "dark"

# Data Sources
MOVIE_SOURCES = [
    "https://editorial.rottentomatoes.com/guide/essential-comedy-movies/",
]

# MovieGod Personality Settings
GREETING_ENABLED = True
PERSONALITY_LEVEL = "high"
SIGN_OFF_ENABLED = True
