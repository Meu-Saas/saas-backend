import asyncpg
from typing import Optional
from contextlib import asynccontextmanager
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Create database connection pool"""
        if not settings.DATABASE_URL:
            logger.warning("DATABASE_URL not set, database features will be disabled")
            return
        
        try:
            is_internal = "railway.internal" in settings.DATABASE_URL
            logger.info(f"Connecting to database (internal={is_internal})")
            
            pool_kwargs = {
                "dsn": settings.DATABASE_URL,
                "min_size": settings.DATABASE_POOL_MIN_SIZE,
                "max_size": settings.DATABASE_POOL_MAX_SIZE,
                "command_timeout": 60
            }
            
            if not is_internal:
                pool_kwargs["ssl"] = "require"
                logger.info("Using SSL for external database connection")
            
            self.pool = await asyncpg.create_pool(**pool_kwargs)
            logger.info("Database connection pool created successfully")
            
            await self.run_migrations()
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")
    
    async def run_migrations(self):
        """Run database migrations"""
        if not self.pool:
            return
        
        try:
            async with self.pool.acquire() as conn:
                from pathlib import Path
                migrations_dir = Path(__file__).parent.parent.parent / "migrations"
                
                migration_files = sorted(migrations_dir.glob("*.sql"))
                
                if not migration_files:
                    logger.warning("No migration files found")
                    return
                
                for migration_file in migration_files:
                    logger.info(f"Running migration: {migration_file.name}")
                    with open(migration_file, "r") as f:
                        migration_sql = f.read()
                    
                    await conn.execute(migration_sql)
                    logger.info(f"Migration {migration_file.name} completed successfully")
                
                logger.info(f"All {len(migration_files)} migrations completed successfully")
        except Exception as e:
            logger.error(f"Failed to run migrations: {e}")
            raise
    
    @asynccontextmanager
    async def acquire(self):
        """Acquire a connection from the pool"""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        
        async with self.pool.acquire() as conn:
            yield conn

db = Database()

async def get_db_connection():
    """Dependency to get database connection"""
    async with db.acquire() as conn:
        yield conn
