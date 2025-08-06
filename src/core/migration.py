"""
Database migration module

This module handles database schema migrations and updates.
"""

import sqlite3
import logging
from typing import List, Dict, Any
from pathlib import Path

from .config import config

class DatabaseMigration:
    """Handles database schema migrations"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.logger = logging.getLogger('migration')
    
    def get_current_schema_version(self) -> int:
        """Get current database schema version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("PRAGMA user_version")
                return cursor.fetchone()[0]
        except Exception:
            return 0
    
    def set_schema_version(self, version: int):
        """Set database schema version"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(f"PRAGMA user_version = {version}")
                conn.commit()
        except Exception as e:
            self.logger.error(f"Failed to set schema version: {e}")
    
    def migrate_from_legacy(self):
        """Migrate from legacy database structure"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Always create fresh database structure
                self.logger.info("Creating fresh database structure...")
                self._create_new_tables(conn)
                self.set_schema_version(1)
                self.logger.info("Database structure created successfully")
                    
        except Exception as e:
            self.logger.error(f"Migration failed: {e}")
            raise
    
    def _create_new_tables(self, conn: sqlite3.Connection):
        """Create new tables with proper structure"""
        # Create new users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP,
                password_changed_at TIMESTAMP,
                require_password_change BOOLEAN DEFAULT 0,
                created_by TEXT DEFAULT 'system'
            )
        """)
        
        # Create users table directly if it doesn't exist
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP,
                password_changed_at TIMESTAMP,
                require_password_change BOOLEAN DEFAULT 0,
                created_by TEXT DEFAULT 'system'
            )
        """)
        
        # Create password history table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users_new (id)
            )
        """)
        
        # Create login attempts table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                success BOOLEAN NOT NULL,
                ip_address TEXT,
                user_agent TEXT,
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create new rooms table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rooms_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL,
                switch_number TEXT,
                port_number TEXT,
                data_center TEXT,
                corridor TEXT,
                floor TEXT,
                photo_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT DEFAULT 'system',
                updated_by TEXT
            )
        """)
        
        # Create data centers table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS data_centers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dc_number TEXT UNIQUE NOT NULL,
                dc_name TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create IP ranges table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ip_ranges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                range_name TEXT NOT NULL,
                start_ip TEXT NOT NULL,
                end_ip TEXT NOT NULL,
                subnet_mask TEXT,
                gateway TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    def _migrate_users_data(self, conn: sqlite3.Connection):
        """Migrate users data from old structure to new"""
        try:
            # Check if old users table exists
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            if not cursor.fetchone():
                return
            
            # Get old users data
            cursor = conn.execute("SELECT * FROM users")
            old_users = cursor.fetchall()
            
            for user in old_users:
                # Extract data from old structure - adjust based on actual old structure
                # Assuming old structure: id, username, password, role, etc.
                if len(user) >= 3:
                    username = user[1] if user[1] else None
                    password_hash = user[2] if user[2] else None
                    role = user[3] if len(user) > 3 and user[3] else 'user'
                    
                    if username and password_hash:
                        # Insert into new table
                        conn.execute("""
                            INSERT INTO users_new (username, password_hash, role, is_active, created_at)
                            VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP)
                        """, (username, password_hash, role))
            
            # Drop old table and rename new one
            conn.execute("DROP TABLE users")
            conn.execute("ALTER TABLE users_new RENAME TO users")
            
        except Exception as e:
            self.logger.error(f"Failed to migrate users data: {e}")
    
    def _migrate_rooms_data(self, conn: sqlite3.Connection):
        """Migrate rooms data from old structure to new"""
        try:
            # Check if old rooms table exists
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='rooms'")
            if not cursor.fetchone():
                return
            
            # Get old rooms data
            cursor = conn.execute("SELECT * FROM rooms")
            old_rooms = cursor.fetchall()
            
            for room in old_rooms:
                # Extract data from old structure (adjust based on actual old structure)
                room_number = room[1] if len(room) > 1 else None
                switch_number = room[2] if len(room) > 2 else None
                port_number = room[3] if len(room) > 3 else None
                data_center = room[4] if len(room) > 4 else None
                corridor = room[5] if len(room) > 5 else None
                floor = room[6] if len(room) > 6 else None
                photo_path = room[7] if len(room) > 7 else None
                
                if room_number:
                    # Insert into new table
                    conn.execute("""
                        INSERT INTO rooms_new (room_number, switch_number, port_number, 
                                            data_center, corridor, floor, photo_path,
                                            created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    """, (room_number, switch_number, port_number, data_center, 
                         corridor, floor, photo_path))
            
            # Drop old table and rename new one
            conn.execute("DROP TABLE rooms")
            conn.execute("ALTER TABLE rooms_new RENAME TO rooms")
            
        except Exception as e:
            self.logger.error(f"Failed to migrate rooms data: {e}")
    
    def run_migrations(self):
        """Run all necessary migrations"""
        current_version = self.get_current_schema_version()
        
        if current_version == 0:
            # Need to migrate from legacy structure
            self.migrate_from_legacy()
        
        self.logger.info(f"Database schema version: {self.get_current_schema_version()}")

# Global migration instance
migration = DatabaseMigration(config.database.path) 