"""
Setup default users for the application

This script creates default users for testing and initial setup.
"""

from .database import db_manager
from ..security import security_manager
from .config import config

def setup_default_users():
    """Setup default users for the application"""
    try:
        # Create root user
        success, message = security_manager.create_user(
            username="root",
            password="Root123!",
            role="root",
            created_by="system"
        )
        if success:
            config.logger.info("Root user created successfully")
        else:
            config.logger.warning(f"Root user creation failed: {message}")
        
        # Create admin user
        success, message = security_manager.create_user(
            username="admin",
            password="Admin123!",
            role="admin",
            created_by="system"
        )
        if success:
            config.logger.info("Admin user created successfully")
        else:
            config.logger.warning(f"Admin user creation failed: {message}")
        
        # Create regular user
        success, message = security_manager.create_user(
            username="user",
            password="User123!",
            role="user",
            created_by="system"
        )
        if success:
            config.logger.info("Regular user created successfully")
        else:
            config.logger.warning(f"Regular user creation failed: {message}")
        
        config.logger.info("Default users setup completed")
        
    except Exception as e:
        config.logger.error(f"Error setting up default users: {e}")

if __name__ == "__main__":
    setup_default_users() 