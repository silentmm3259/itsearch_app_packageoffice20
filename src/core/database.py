"""
Database management module

This module provides database connection management, query execution,
and database utilities for the application.
"""

import sqlite3
import logging
from contextlib import contextmanager
from typing import Generator, Optional, Dict, Any, List, Tuple
from pathlib import Path
import threading
from datetime import datetime
import json

from .config import config, log_exceptions

class DatabaseError(Exception):
    """Base exception for database-related errors"""
    pass

class DatabaseConnectionError(DatabaseError):
    """Raised when database connection fails"""
    pass

class DatabaseQueryError(DatabaseError):
    """Raised when database query fails"""
    pass

class DatabaseManager:
    """
    Database manager with connection pooling and error handling
    
    This class provides a centralized way to manage database connections,
    execute queries, and handle database operations with proper error handling.
    """
    
    def __init__(self, db_path: str):
        """
        Initialize database manager
        
        Args:
            db_path: Path to the database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger('database')
        self._lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables and indexes"""
        # Run migrations first
        from .migration import migration
        migration.run_migrations()
        
        # Create tables and indexes after migration
        with self.get_connection() as conn:
            self._create_tables(conn)
        
        # Create indexes in a separate connection
        with self.get_connection() as conn:
            self._create_indexes(conn)
    
    def _create_tables(self, conn: sqlite3.Connection):
        """Create database tables if they don't exist"""
        # Users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                is_active INTEGER DEFAULT 1,
                password_changed INTEGER DEFAULT 0,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL
            )
        """)
        
        # Password history table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Login attempts table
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
        
        # Rooms table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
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
        
        # Data centers table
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
        
        # IP ranges table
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
    
    def _create_indexes(self, conn: sqlite3.Connection):
        """Create database indexes for better performance"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
            "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
            "CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active)",
            "CREATE INDEX IF NOT EXISTS idx_rooms_room_number ON rooms(room_number)",
            "CREATE INDEX IF NOT EXISTS idx_rooms_dc ON rooms(data_center)",
            "CREATE INDEX IF NOT EXISTS idx_rooms_switch ON rooms(switch_number)",
            "CREATE INDEX IF NOT EXISTS idx_login_attempts_username ON login_attempts(username)",
            "CREATE INDEX IF NOT EXISTS idx_login_attempts_time ON login_attempts(attempted_at)",
            "CREATE INDEX IF NOT EXISTS idx_password_history_user ON password_history(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_dc_number ON data_centers(dc_number)"
        ]
        
        for index_sql in indexes:
            conn.execute(index_sql)
    
    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Context manager for database connections
        
        Yields:
            sqlite3.Connection: Database connection
            
        Raises:
            DatabaseConnectionError: If connection fails
        """
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.row_factory = sqlite3.Row
            
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys = ON")
            
            # Set journal mode to WAL for better concurrency
            conn.execute("PRAGMA journal_mode = WAL")
            
            yield conn
            conn.commit()
            
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Database connection error: {e}")
            raise DatabaseConnectionError(f"Failed to connect to database: {e}")
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Unexpected database error: {e}")
            raise DatabaseError(f"Database operation failed: {e}")
        finally:
            if conn:
                conn.close()
    
    @log_exceptions(logging.getLogger('database'))
    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """
        Execute a SELECT query
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of results as sqlite3.Row objects
            
        Raises:
            DatabaseQueryError: If query execution fails
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                return cursor.fetchall()
        except sqlite3.Error as e:
            self.logger.error(f"Query execution error: {e}")
            raise DatabaseQueryError(f"Query execution failed: {e}")
    
    @log_exceptions(logging.getLogger('database'))
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Execute an INSERT, UPDATE, or DELETE query
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Number of affected rows
            
        Raises:
            DatabaseQueryError: If query execution fails
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                return cursor.rowcount
        except sqlite3.Error as e:
            self.logger.error(f"Update execution error: {e}")
            raise DatabaseQueryError(f"Update execution failed: {e}")
    
    @log_exceptions(logging.getLogger('database'))
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """
        Execute the same query with multiple parameter sets
        
        Args:
            query: SQL query string
            params_list: List of parameter tuples
            
        Returns:
            Total number of affected rows
            
        Raises:
            DatabaseQueryError: If query execution fails
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.executemany(query, params_list)
                return cursor.rowcount
        except sqlite3.Error as e:
            self.logger.error(f"Batch execution error: {e}")
            raise DatabaseQueryError(f"Batch execution failed: {e}")
    
    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Get information about table structure
        
        Args:
            table_name: Name of the table
            
        Returns:
            List of column information dictionaries
        """
        query = "PRAGMA table_info(?)"
        rows = self.execute_query(query, (table_name,))
        return [dict(row) for row in rows]
    
    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists
        
        Args:
            table_name: Name of the table
            
        Returns:
            True if table exists, False otherwise
        """
        query = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name=?
        """
        result = self.execute_query(query, (table_name,))
        return len(result) > 0
    
    def get_table_count(self, table_name: str) -> int:
        """
        Get the number of rows in a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Number of rows in the table
        """
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
    
    def backup_database(self, backup_path: str) -> bool:
        """
        Create a backup of the database
        
        Args:
            backup_path: Path where backup should be saved
            
        Returns:
            True if backup successful, False otherwise
        """
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            self.logger.info(f"Database backed up to: {backup_path}")
            return True
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False
    
    def optimize_database(self) -> bool:
        """
        Optimize database performance
        
        Returns:
            True if optimization successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                conn.execute("VACUUM")
                conn.execute("ANALYZE")
                self.logger.info("Database optimization completed")
                return True
        except Exception as e:
            self.logger.error(f"Database optimization failed: {e}")
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """
        Get database statistics
        
        Returns:
            Dictionary containing database statistics
        """
        stats = {
            'database_path': str(self.db_path),
            'database_size': self.db_path.stat().st_size if self.db_path.exists() else 0,
            'tables': {}
        }
        
        # Get table information
        tables = ['users', 'rooms', 'data_centers', 'ip_ranges', 'login_attempts', 'password_history']
        for table in tables:
            if self.table_exists(table):
                stats['tables'][table] = self.get_table_count(table)
        
        return stats

# Global database manager instance
db_manager = DatabaseManager(config.database.path) 