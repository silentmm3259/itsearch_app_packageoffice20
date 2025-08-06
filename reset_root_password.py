"""
Reset Root Password Script

This script resets the root user's password and can optionally force a password
change on the next login. It provides a command-line interface for the operation.
"""

import sys
import logging
from root_management import reset_root_password

if __name__ == "__main__":
    # This will handle the command-line interface and call the reset_root_password function
    sys.exit(reset_root_password())