"""Database operations and connection management."""

import os
from typing import Generator
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from loguru import logger

from src.data.models import Base
from src.config.settings import get_settings

settings = get_settings()

# Create database engine
if settings.database_url.startswith("sqlite"):
    # SQLite configuration
    engine = create_engine(
        settings.database_url,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
        echo=settings.debug
    )
else:
    # PostgreSQL/MySQL configuration
    engine = create_engine(
        settings.database_url,
        echo=settings.debug,
        pool_pre_ping=True
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables() -> None:
    """Create all database tables."""
    try:
        # Ensure data directory exists for SQLite
        if settings.database_url.startswith("sqlite"):
            os.makedirs("data", exist_ok=True)
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database() -> None:
    """Initialize database with tables and initial data."""
    try:
        create_tables()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


class DatabaseManager:
    """Database manager for common operations."""
    
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def close_session(self, session: Session) -> None:
        """Close a database session."""
        session.close()
    
    def health_check(self) -> bool:
        """Check database connection health."""
        try:
            with self.get_session() as session:
                # Use text() for raw SQL queries in SQLAlchemy 2.0+
                from sqlalchemy import text
                session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    def get_table_info(self) -> dict:
        """Get information about database tables."""
        try:
            metadata = MetaData()
            metadata.reflect(bind=self.engine)
            return {
                table_name: {
                    "columns": [col.name for col in table.columns],
                    "primary_key": [col.name for col in table.primary_key.columns]
                }
                for table_name, table in metadata.tables.items()
            }
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return {}


# Global database manager instance
db_manager = DatabaseManager()
