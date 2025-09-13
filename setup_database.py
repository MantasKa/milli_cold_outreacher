#!/usr/bin/env python3
"""
Database Setup Script
Initialize the database with AI models
"""
import sys
import os
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.data.database import init_database
from config import settings

def main():
    """Main setup function"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Starting database setup...")
        
        # Create data directory if it doesn't exist
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        # Initialize database
        db_manager = init_database()
        
        # Test connection
        if db_manager.test_connection():
            logger.info("Database connection test passed")
        else:
            logger.error("Database connection test failed")
            return 1
        
        # Get table info
        table_info = db_manager.get_table_info()
        logger.info(f"Database setup completed with {len(table_info)} tables:")
        
        for table_name, columns in table_info.items():
            logger.info(f"  - {table_name}: {len(columns)} columns")
        
        logger.info("Database setup completed successfully!")
        return 0
        
    except Exception as e:
        logger.error(f"Database setup failed: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
