"""
Database connection and session management.

Supports both SQLite (default) and remote databases (PostgreSQL, MySQL).
Uses async SQLAlchemy for non-blocking database operations.
"""

from typing import AsyncGenerator
from pathlib import Path
import logging
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import select, delete
import config


logger = logging.getLogger(__name__)


def get_database_url() -> str:
    """
    Get database URL from config settings.
    
    If DATABASE_URL is not set in config, defaults to a local SQLite database
    at the path specified by LOCAL_DATABASE_PATH (default: ./data/backtesting.db).
    Automatically converts paths to absolute and uses correct SQLAlchemy URL format.
    
    Returns:
        Database URL string compatible with async SQLAlchemy (e.g., 
        'sqlite+aiosqlite:///absolute/path/to/db.db' or 
        'postgresql+asyncpg://user:pass@host/db').
    """
    settings = config.get_settings()
    db_url = settings.database_url
    local_db_path = settings.local_database_path
    
    if not db_url:
        # Default to local SQLite database
        db_file = Path(local_db_path).resolve()            # absolute path
        db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"   # produces correct URL on Unix/Windows
    
    return db_url


# Create async engine
# For SQLite: use StaticPool and check_same_thread=False for async compatibility
database_url = get_database_url()
is_sqlite = database_url.startswith("sqlite")

engine = create_async_engine(
    make_url(database_url),
    echo=False,  # Set to True for SQL query logging during development
    connect_args={"check_same_thread": False} if is_sqlite else {},
    poolclass=StaticPool if is_sqlite else None,
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

#done
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to provide database sessions to FastAPI endpoints.
    
    Usage in FastAPI:
        @router.get("/items")
        async def read_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    
    Yields:
        AsyncSession: Database session that auto-commits or rolls back.
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# done
async def init_db() -> None:
    """
    Initialize database by creating all tables.    
    Called during application startup in main.py lifespan.
    """
    from db.models import Base
    
    async with engine.begin() as conn:
        # Create all tables (idempotent, but we only do this on first run for SQLite file)
        await conn.run_sync(Base.metadata.create_all)

    await _cleanup_missing_downloaded_data_files()

# done
async def close_db() -> None:
    """
    Close database connections.
    
    Called during application shutdown in main.py lifespan.
    """
    await engine.dispose()

async def reinit_db() -> None:
    """
    Reinitialize database engine and session maker with updated settings.
    
    This function recreates the global engine and async_session_maker after
    configuration changes (e.g., changing LOCAL_DATABASE_PATH in .env).
    
    Steps:
        1. Recreate engine with fresh database URL from config
        2. Recreate session maker bound to new engine
        3. Initialize database schema (create tables if needed)
    
    Note: Should be called after close_db() to properly dispose old connections.
    Called from admin API endpoint after settings change.
    """
    global engine, async_session_maker, database_url, is_sqlite

    # Close existing database connections
    await close_db()
    
    # Get new database URL from refreshed config
    database_url = get_database_url()
    is_sqlite = database_url.startswith("sqlite")
    
    # Create new engine with updated URL
    engine = create_async_engine(
        make_url(database_url),
        echo=False,
        connect_args={"check_same_thread": False} if is_sqlite else {},
        poolclass=StaticPool if is_sqlite else None,
    )
    
    # Create new session maker bound to new engine
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    # Initialize schema on new database
    await init_db()


async def _cleanup_missing_downloaded_data_files() -> None:
    """Ensure each downloaded_data entry still has its Parquet file; delete stale rows."""
    from db.models import DownloadedData
    from data_store.data_store import ParquetDataStore

    async with async_session_maker() as session:
        result = await session.execute(select(DownloadedData))
        records = result.scalars().all()
        if not records:
            return

        missing_ids: list[int] = []
        for record in records:
            file_path = ParquetDataStore.build_data_path(
                record.source,
                record.symbol,
                record.timeframe,
                record.from_date,
                record.to_date,
                asset_type=record.asset_type,
            )
            if not file_path.exists():
                missing_ids.append(record.id)

        if not missing_ids:
            return

        await session.execute(
            delete(DownloadedData).where(DownloadedData.id.in_(missing_ids))
        )
        await session.commit()
        logger.warning(
            "Removed %s downloaded_data rows referencing missing files", len(missing_ids)
        )
