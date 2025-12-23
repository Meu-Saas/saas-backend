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
            is_localhost = "localhost" in settings.DATABASE_URL or "127.0.0.1" in settings.DATABASE_URL
            logger.info(f"Connecting to database (internal={is_internal}, localhost={is_localhost})")
            
            pool_kwargs = {
                "dsn": settings.DATABASE_URL,
                "min_size": settings.DATABASE_POOL_MIN_SIZE,
                "max_size": settings.DATABASE_POOL_MAX_SIZE,
                "command_timeout": 60
            }
            
            # Only use SSL for external non-localhost connections
            if not is_internal and not is_localhost:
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
        """Run database migrations with tracking"""
        if not self.pool:
            return
        
        try:
            async with self.pool.acquire() as conn:
                from pathlib import Path
                
                await conn.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        filename TEXT PRIMARY KEY,
                        applied_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                migrations_dir = Path(__file__).parent.parent.parent / "migrations"
                migration_files = sorted(migrations_dir.glob("*.sql"))
                
                if not migration_files:
                    logger.warning("No migration files found")
                    return
                
                applied = await conn.fetch("SELECT filename FROM schema_migrations")
                applied_filenames = {row['filename'] for row in applied}
                
                for migration_file in migration_files:
                    filename = migration_file.name
                    
                    if filename in applied_filenames:
                        logger.info(f"Migration {filename} already applied, skipping")
                        continue
                    
                    if filename == "001_initial_schema.sql":
                        table_exists = await conn.fetchval(
                            "SELECT to_regclass('public.users') IS NOT NULL"
                        )
                        if table_exists:
                            logger.info(f"Core tables exist, marking {filename} as applied without executing")
                            await conn.execute(
                                "INSERT INTO schema_migrations (filename) VALUES ($1)",
                                filename
                            )
                            continue
                    
                    logger.info(f"Applying migration: {filename}")
                    
                    async with conn.transaction():
                        with open(migration_file, "r") as f:
                            migration_sql = f.read()
                        
                        await conn.execute(migration_sql)
                        await conn.execute(
                            "INSERT INTO schema_migrations (filename) VALUES ($1)",
                            filename
                        )
                    
                    logger.info(f"Migration {filename} applied successfully")
                
                logger.info("All migrations completed successfully")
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


async def get_pool() -> asyncpg.Pool:
    """Get the database connection pool"""
    if not db.pool:
        raise RuntimeError("Database pool not initialized")
    return db.pool
