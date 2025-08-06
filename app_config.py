import os
import sys
from pathlib import Path

# Determine if running as a bundled executable
if getattr(sys, 'frozen', False):
    # Running in a bundle
    BASE_DIR = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(sys.executable).parent
    IS_BUNDLED = True
else:
    # Running in a normal Python environment
    BASE_DIR = Path(__file__).parent
    IS_BUNDLED = False

# Application paths
APP_NAME = "ITSearch"
VERSION = "1.0.0"

# Database configuration
if IS_BUNDLED:
    DB_DIR = BASE_DIR / 'db'
else:
    DB_DIR = BASE_DIR / 'db'
    
DB_DIR.mkdir(exist_ok=True, parents=True)

# Database file paths
DB_PATH = str(DB_DIR / 'encrypted_data_center.db')
BACKUP_DIR = DB_DIR / 'backups'
BACKUP_DIR.mkdir(exist_ok=True, parents=True)

# Logging configuration
LOG_DIR = BASE_DIR / 'LOG'
LOG_DIR.mkdir(exist_ok=True, parents=True)
LOG_FILE = str(LOG_DIR / 'itsearch.log')
ERROR_LOG = str(LOG_DIR / 'error.log')

# Assets
ASSETS_DIR = BASE_DIR / 'assets'
if not ASSETS_DIR.exists() and not IS_BUNDLED:
    ASSETS_DIR = BASE_DIR / 'photos'  # Fallback to photos directory

# UI Configuration
UI_REFRESH_RATE = 1000  # milliseconds
MAX_LOG_LINES = 1000

# Security settings
PASSWORD_HASH_ITERATIONS = 100000
SESSION_TIMEOUT = 3600  # 1 hour in seconds
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = 900  # 15 minutes in seconds

# Backup settings
BACKUP_HOUR = 2  # 2 AM
BACKUP_RETENTION_DAYS = 7

def get_asset_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = Path(sys._MEIPASS)
    else:
        base_path = BASE_DIR
        
    return str(base_path / relative_path)

def setup_directories():
    """Ensure all required directories exist"""
    directories = [DB_DIR, BACKUP_DIR, LOG_DIR, ASSETS_DIR]
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            # Create a .gitkeep file to ensure the directory is tracked in git
            if not os.listdir(directory):
                with open(os.path.join(directory, '.gitkeep'), 'w') as f:
                    pass
        except Exception as e:
            print(f"Warning: Could not create directory {directory}: {e}")

# Initialize directories on import
setup_directories()

# Ensure LOG_DIR is in the path for file logging
os.makedirs(LOG_DIR, exist_ok=True)
