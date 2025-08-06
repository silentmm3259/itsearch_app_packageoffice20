import os
import sys
import logging
import socket
from pathlib import Path
from logging.handlers import RotatingFileHandler

# ===== Basic Application Settings =====
# Get the directory where the script is located
BASE_DIR = Path(__file__).parent.absolute()
os.makedirs(BASE_DIR, exist_ok=True)

# ===== Database Configuration =====
# Database directory and file paths
DB_DIR = BASE_DIR / "db"
os.makedirs(DB_DIR, exist_ok=True)
DB_NAME = str(DB_DIR / "encrypted_data_center.db")

# ===== Logging Configuration =====
LOG_DIR = BASE_DIR / "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_LEVEL = logging.INFO
LOG_MAX_SIZE = 5 * 1024 * 1024  # 5MB
LOG_BACKUP_COUNT = 5

# ===== Network Configuration =====
# Get local IP address
try:
    # Try to get local IP by connecting to Google's DNS
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    LOCAL_IP = s.getsockname()[0]
    s.close()
except:
    try:
        # Fallback to hostname resolution
        LOCAL_IP = socket.gethostbyname(socket.gethostname())
    except:
        LOCAL_IP = "127.0.0.1"

# Server settings (if running in server mode)
SERVER_HOST = "0.0.0.0"  # Bind to all network interfaces
SERVER_PORT = 8080
SERVER_DEBUG = False

# ===== Security Settings =====
# Password hashing
PASSWORD_SALT_LENGTH = 32
HASH_ITERATIONS = 100000
SESSION_TIMEOUT = 3600  # 1 hour
MAX_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_TIME = 900  # 15 minutes

def setup_logging(log_name: str, log_level: int = None) -> logging.Logger:
    """
    Initialize logging with rotation and console output.

    Args:
        log_name (str): Name of the log file (without extension).
        log_level (int, optional): Logging level. Defaults to LOG_LEVEL.

    Returns:
        logging.Logger: Configured logger instance.
    """
    if log_level is None:
        log_level = LOG_LEVEL
    
    # Create logger
    logger = logging.getLogger(log_name)
    logger.setLevel(log_level)
    
    # Prevent adding handlers multiple times in case of module reload
    if logger.handlers:
        return logger
    
    # Create formatters
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_formatter = logging.Formatter("%(levelname)s: %(message)s")
    
    # Create file handler
    log_file = RotatingFileHandler(
        LOG_DIR / f"{log_name}.log",
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    log_file.setFormatter(file_formatter)
    log_file.setLevel(log_level)
    
    # Create console handler
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(console_formatter)
    console.setLevel(logging.WARNING)  # Only show warnings and above in console
    
    # Add handlers
    logger.addHandler(log_file)
    logger.addHandler(console)
    
    return logger

def get_network_info() -> dict:
    """Get network information for the current machine."""
    return {
        "hostname": socket.gethostname(),
        "ip_address": LOCAL_IP,
        "server_port": SERVER_PORT,
        "server_url": f"http://{LOCAL_IP}:{SERVER_PORT}"
    }
