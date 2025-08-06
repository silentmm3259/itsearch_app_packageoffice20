#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import logging
from pathlib import Path
from new_auth_system import AuthSystem, UserRole

def setup_logging():
    """Configure logging for the application"""
    log_dir = Path("logs")
    try:
        log_dir.mkdir(exist_ok=True)
        print(f"Log directory: {log_dir.absolute()}")
        
        # Clear previous log handlers
        logging.getLogger().handlers = []
        
        # Configure logging
        logging.basicConfig(
            level=logging.DEBUG,  # More verbose logging
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'auth_setup.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)  # Ensure output to console
            ]
        )
        logger = logging.getLogger(__name__)
        logger.info("Logging configured successfully")
        return logger
    except Exception as e:
        print(f"Error setting up logging: {e}")
        # Fallback to basic console logging
        logging.basicConfig(level=logging.DEBUG, format='%(message)s')
        return logging.getLogger(__name__)

def setup_directories():
    """Create necessary directories"""
    dirs = ["db", "backups", "logs"]
    for dir_name in dirs:
        try:
            path = Path(dir_name)
            path.mkdir(exist_ok=True)
            logger.info(f"Directory created/verified: {path.absolute()}")
        except Exception as e:
            logger.error(f"Error creating directory {dir_name}: {e}")
            raise

def initialize_auth_system():
    """Initialize the authentication system"""
    try:
        logger.info("Initializing authentication system...")
        auth = AuthSystem()
        logger.info("AuthSystem instance created")
        
        # Check if root user exists
        logger.info("Checking for root user...")
        root_user = auth.authenticate("root", "root123")
        
        if not root_user:
            logger.info("Root user not found, creating...")
            # Create root user if it doesn't exist
            hashed_pw = auth._hash_password("root123")
            logger.debug(f"Hashed password for root: {hashed_pw}")
            
            cursor = auth.conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, is_active, created_at)
                VALUES (?, ?, ?, 1, datetime('now'))
                """,
                ("root", hashed_pw, UserRole.ROOT.value)
            )
            auth.conn.commit()
            logger.info("✅ Root user created successfully")
            print("✅ Root user created successfully")
        else:
            logger.info("Root user already exists")
            print("ℹ️ Root user already exists")
            
        return True
    except Exception as e:
        logger.exception("Error initializing auth system")
        print(f"❌ Error initializing auth system: {e}")
        return False

def check_database():
    """Check if the database is properly set up"""
    try:
        logger.info("Checking database setup...")
        auth = AuthSystem()
        
        # Get database connection
        db_path = os.path.join('db', 'auth_system.db')
        if not os.path.exists(db_path):
            logger.error(f"Database file not found: {db_path}")
            print(f"❌ Database file not found: {db_path}")
            return False
            
        # Connect to the database directly to check tables
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables]
        
        logger.info(f"Database tables: {', '.join(table_names) if table_names else 'No tables found'}")
        print(f"\n📊 Database tables: {', '.join(table_names) if table_names else 'None'}")
        
        # Check if users table exists and has data
        if 'users' in table_names:
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            logger.info(f"Found {user_count} users in the database")
            print(f"👥 Total users: {user_count}")
            
            # List all users
            cursor.execute("SELECT username, role, is_active FROM users")
            users = cursor.fetchall()
            
            print("\n📋 User Accounts:")
            print("-" * 50)
            print(f"{'Username':<20} {'Role':<10} {'Status'}")
            print("-" * 50)
            for user in users:
                status = "Active" if user[2] else "Inactive"
                print(f"{user[0]:<20} {user[1]:<10} {status}")
            print("-" * 50)
        
        # Check if root user exists using auth system's method
        root_user = auth.authenticate("root", "root123")
        
        if root_user:
            status = "Active" if root_user.get('is_active', True) else "Inactive"
            role = root_user.get('role', 'UNKNOWN')
            logger.info(f"Root user found: root (Role: {role}, Status: {status})")
            print(f"\n🔑 Root user: root (Role: {role}, Status: {status})")
            print("   Default password: root123")
        else:
            logger.warning("Root user not found or authentication failed")
            print("\n⚠️  Root user not found or authentication failed")
        
        # Close the database connection
        cursor.close()
        conn.close()
        
        return True
    except Exception as e:
        logger.exception("Error checking database")
        print(f"❌ Error checking database: {e}")
        try:
            cursor.close()
            conn.close()
        except:
            pass
        return False

def print_banner():
    """Print a nice banner"""
    banner = """
    ╔══════════════════════════════════════════════╗
    ║       Authentication System Setup            ║
    ╚══════════════════════════════════════════════╝
    """
    print(banner)

def main():
    """Main function"""
    print_banner()
    logger.info("Starting authentication system setup...")
    print("🔍 Checking system requirements...")
    
    try:
        # Setup directories
        print("\n📂 Setting up directories...")
        setup_directories()
        print("✅ Directories ready")
        
        # Initialize auth system
        print("\n🔑 Initializing authentication system...")
        if not initialize_auth_system():
            logger.error("Failed to initialize authentication system")
            print("❌ Failed to initialize authentication system")
            return 1
        
        # Verify database setup
        print("\n🔍 Verifying database setup...")
        if not check_database():
            logger.error("Database verification failed")
            print("❌ Database verification failed")
            return 1
        
        logger.info("Authentication system setup completed successfully!")
        
        # Final message
        print("\n" + "="*60)
        print("✅ AUTHENTICATION SYSTEM SETUP COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\n🔑 Default root credentials:")
        print("   Username: root")
        print("   Password: root123")
        print("\n⚠️  IMPORTANT: Change the default password after first login!")
        print("   You can use the web interface or run:")
        print("   python test_auth.py login root root123")
        print("\n🌐 To start the application, run:")
        print("   python main.py")
        print("="*60 + "\n")
        
        return 0
    except Exception as e:
        logger.exception("Fatal error during setup")
        print("\n❌ FATAL ERROR DURING SETUP!")
        print(f"   Error: {str(e)}")
        print("   Check the log file for more details: logs/auth_setup.log")
        return 1

if __name__ == "__main__":
    logger = setup_logging()
    sys.exit(main())
