import os
import sys
from pathlib import Path
import pandas as pd
from src.scraper import scrape_rotten_tomatoes
from src.embeddings import generate_embeddings, check_ollama_connection, test_embeddings

def create_directory_structure():
    """Create necessary directories"""
    directories = [
        'data/raw',
        'data/processed',
        'data/chroma_db',
        'src',
        'app',
        'logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")

def setup_environment():
    """Setup and validate environment"""
    print("Setting up MovieGod Environment...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or python_version.minor < 8:
        print("Error: Python 3.8+ required")
        return False
    
    print(f"Python {python_version.major}.{python_version.minor}")
    
    # Create directories
    create_directory_structure()
    
    # Check Ollama connection
    if not check_ollama_connection():
        print("Error: Ollama setup failed!")
        print("Please ensure:")
        print("1. Ollama is installed and running")
        print("2. Required models are pulled:")
        print("   - ollama pull nomic-embed-text")
        print("   - ollama pull deepseek-r1")
        return False
    
    return True

def scrape_movies(max_movies=50):
    """Scrape movies from Rotten Tomatoes"""
    print(f"Scraping {max_movies} movies from Rotten Tomatoes...")
    
    urls = [
        "https://editorial.rottentomatoes.com/guide/essential-comedy-movies/",
    ]
    
    all_movies = []
    
    for url in urls:
        print(f"Scraping: {url}")
        df = scrape_rotten_tomatoes(url, max_movies=max_movies)
        if not df.empty:
            all_movies.append(df)
        
    if all_movies:
        combined_df = pd.concat(all_movies, ignore_index=True)
        combined_df = combined_df.drop_duplicates(subset=['title'], keep='first')
        csv_path = 'data/raw/movies.csv'
        combined_df.to_csv(csv_path, index=False)
        print(f"Saved {len(combined_df)} unique movies to {csv_path}")
        return combined_df
    
    return pd.DataFrame()

def setup_embeddings(df):
    """Setup embeddings and ChromaDB"""
    print("Setting up embeddings...")
    
    try:
        collection = generate_embeddings(df)
        if collection is None:
            print("Error: Embedding setup failed!")
            return False
        
        # Test the system
        print("Testing recommendation system...")
        if test_embeddings():
            print("Embedding system working!")
            return True
        else:
            print("Error: Embedding test failed!")
            return False
            
    except Exception as e:
        print(f"Error: Embedding setup failed: {e}")
        return False

def create_launch_script():
    """Create convenient launch script"""
    # Windows batch script
    batch_script = """@echo off
REM MovieGod Launch Script for Windows

echo Starting MovieGod...
echo Make sure Ollama is running: ollama serve
echo.

REM Activate virtual environment if it exists
if exist "myvenv\\Scripts\\activate.bat" (
    echo Activating virtual environment...
    call myvenv\\Scripts\\activate.bat
)

REM Launch Streamlit
echo Launching MovieGod interface...
streamlit run app/streamlit_app.py --server.port 8501 --server.headless true

echo MovieGod interface available at: http://localhost:8501
pause
"""
    
    with open('launch_moviegod.bat', 'w') as f:
        f.write(batch_script)
    
    # Unix shell script
    shell_script = """#!/bin/bash
# MovieGod Launch Script for Unix/Linux/Mac

echo "Starting MovieGod..."
echo "Make sure Ollama is running: ollama serve"
echo ""

# Activate virtual environment if it exists
if [ -d "myvenv" ]; then
    echo "Activating virtual environment..."
    source myvenv/bin/activate
fi

# Launch Streamlit
echo "Launching MovieGod interface..."
streamlit run app/streamlit_app.py --server.port 8501 --server.headless true

echo "MovieGod interface available at: http://localhost:8501"
"""
    
    with open('launch_moviegod.sh', 'w') as f:
        f.write(shell_script)
    
    # Make shell script executable (Unix/Linux/Mac)
    try:
        os.chmod('launch_moviegod.sh', 0o755)
    except:
        pass
    
    print("Created launch scripts:")
    print("   - launch_moviegod.bat (Windows)")
    print("   - launch_moviegod.sh (Unix/Linux/Mac)")

def create_config_file():
    """Create configuration file"""
    config_content = """# MovieGod Configuration File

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
"""
    
    with open('config.py', 'w') as f:
        f.write(config_content)
    
    print("Created config.py")

def validate_installation():
    """Validate that everything is set up correctly"""
    print("Validating MovieGod installation...")
    
    checks = []
    
    # Check directories
    required_dirs = ['data/raw', 'data/chroma_db', 'src', 'app']
    for directory in required_dirs:
        if os.path.exists(directory):
            checks.append(f"Directory {directory} exists")
        else:
            checks.append(f"Directory {directory} missing")
    
    # Check files
    required_files = ['data/raw/movies.csv', 'src/scraper.py', 'src/embeddings.py']
    for file_path in required_files:
        if os.path.exists(file_path):
            checks.append(f"File {file_path} exists")
        else:
            checks.append(f"File {file_path} missing")
    
    # Check ChromaDB
    try:
        import chromadb
        chroma_client = chromadb.PersistentClient(path='data/chroma_db')
        collections = chroma_client.list_collections()
        if collections:
            checks.append(f"ChromaDB has {len(collections)} collections")
        else:
            checks.append("ChromaDB has no collections")
    except Exception as e:
        checks.append(f"ChromaDB error: {e}")
    
    # Print results
    for check in checks:
        print(check)
    
    # Overall status
    failed_checks = [c for c in checks if "missing" in c or "error" in c.lower()]
    if failed_checks:
        print(f"\n{len(failed_checks)} issues found!")
        return False
    else:
        print("\nAll checks passed! MovieGod is ready!")
        return True

def main():
    """Main setup function"""
    print("=" * 50)
    print("MovieGod Setup & Installation")
    print("=" * 50)
    
    # Setup environment
    if not setup_environment():
        print("Error: Environment setup failed!")
        return False
    
    # Check if movies already exist
    csv_path = 'data/raw/movies.csv'
    if os.path.exists(csv_path):
        print(f"Found existing movie data at {csv_path}")
        df = pd.read_csv(csv_path)
        print(f"Loaded {len(df)} movies")
    else:
        # Scrape movies
        df = scrape_movies()
        if df.empty:
            print("Error: No movies scraped!")
            return False
    
    # Setup embeddings
    if not setup_embeddings(df):
        print("Error: Embedding setup failed!")
        return False
    
    # Create additional files
    create_config_file()
    create_launch_script()
    
    # Validate installation
    if not validate_installation():
        print("Error: Installation validation failed!")
        return False
    
    print("\n" + "=" * 50)
    print("MovieGod Setup Complete!")
    print("=" * 50)
    print()
    print("To start MovieGod:")
    print("   Windows: double-click launch_moviegod.bat")
    print("   Unix/Linux/Mac: ./launch_moviegod.sh")
    print("   Manual: streamlit run app/streamlit_app.py")
    print()
    print("MovieGod will be available at: http://localhost:8501")
    print()
    print("May your movie choices be divine!")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSetup interrupted by user")
    except Exception as e:
        print(f"\nSetup failed with error: {e}")
        import traceback
        traceback.print_exc()