"""
Database initialization and management
"""
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from config import settings
from .ai_models import Base

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database management class"""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection"""
        try:
            # Create engine
            self.engine = create_engine(
                settings.DATABASE_URL,
                echo=settings.DEBUG,
                pool_pre_ping=True
            )
            
            # Create session factory
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            logger.info("Database connection initialized")
            
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def create_tables(self):
        """Create all tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
            
        except SQLAlchemyError as e:
            logger.error(f"Error creating tables: {str(e)}")
            raise
    
    def drop_tables(self):
        """Drop all tables"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
            
        except SQLAlchemyError as e:
            logger.error(f"Error dropping tables: {str(e)}")
            raise
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                return result.fetchone()[0] == 1
                
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def get_table_info(self):
        """Get information about database tables"""
        try:
            with self.engine.connect() as connection:
                # Get table names
                result = connection.execute(text("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name NOT LIKE 'sqlite_%'
                """))
                
                tables = [row[0] for row in result.fetchall()]
                
                # Get table details
                table_info = {}
                for table in tables:
                    result = connection.execute(text(f"PRAGMA table_info({table})"))
                    columns = [{"name": row[1], "type": row[2], "not_null": row[3]} for row in result.fetchall()]
                    table_info[table] = columns
                
                return table_info
                
        except Exception as e:
            logger.error(f"Error getting table info: {str(e)}")
            return {}
    
    def backup_database(self, backup_path: str):
        """Backup database"""
        try:
            import shutil
            import os
            
            # Get database file path
            db_path = settings.DATABASE_URL.replace("sqlite:///", "")
            
            if os.path.exists(db_path):
                shutil.copy2(db_path, backup_path)
                logger.info(f"Database backed up to {backup_path}")
                return True
            else:
                logger.error(f"Database file not found: {db_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error backing up database: {str(e)}")
            return False
    
    def restore_database(self, backup_path: str):
        """Restore database from backup"""
        try:
            import shutil
            import os
            
            # Get database file path
            db_path = settings.DATABASE_URL.replace("sqlite:///", "")
            
            if os.path.exists(backup_path):
                shutil.copy2(backup_path, db_path)
                logger.info(f"Database restored from {backup_path}")
                return True
            else:
                logger.error(f"Backup file not found: {backup_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error restoring database: {str(e)}")
            return False

def init_database():
    """Initialize database with all tables"""
    try:
        db_manager = DatabaseManager()
        
        # Test connection
        if not db_manager.test_connection():
            raise Exception("Database connection test failed")
        
        # Create tables
        db_manager.create_tables()
        
        # Log table info
        table_info = db_manager.get_table_info()
        logger.info(f"Database initialized with {len(table_info)} tables")
        
        return db_manager
        
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise

def get_database_session():
    """Get database session for use in other modules"""
    db_manager = DatabaseManager()
    return db_manager.get_session()

# Global database manager instance
db_manager = None

def get_db_manager():
    """Get global database manager instance"""
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager()
    return db_manager
