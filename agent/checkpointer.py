"""PostgreSQL checkpointer for LangGraph state persistence."""

import os

from dotenv import load_dotenv
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool

load_dotenv()

CHECKPOINT_DB_URL = os.getenv(
    "CHECKPOINT_DB_URL",
    "postgresql://agent:agent_password@localhost:5432/starbucks_agent"
)

# Global connection pool for checkpointer
_pool: AsyncConnectionPool | None = None
_setup_done: bool = False


async def get_connection_pool() -> AsyncConnectionPool:
    """Get or create the async connection pool."""
    global _pool
    if _pool is None:
        _pool = AsyncConnectionPool(
            conninfo=CHECKPOINT_DB_URL,
            min_size=1,
            max_size=10,
            open=False,
        )
        await _pool.open()
    return _pool


async def setup_checkpointer_tables() -> None:
    """
    Set up checkpoint tables using autocommit mode.
    
    CREATE INDEX CONCURRENTLY cannot run inside a transaction block,
    so we use a separate connection with autocommit enabled.
    """
    global _setup_done
    if _setup_done:
        return
    
    # Use a separate connection with autocommit for setup
    async with await AsyncConnection.connect(
        CHECKPOINT_DB_URL,
        autocommit=True,
    ) as conn:
        checkpointer = AsyncPostgresSaver(conn)
        await checkpointer.setup()
    
    _setup_done = True


async def get_checkpointer() -> AsyncPostgresSaver:
    """
    Get an AsyncPostgresSaver instance for LangGraph state persistence.
    
    This creates the necessary checkpoint tables if they don't exist.
    """
    # Run setup with autocommit (only once)
    await setup_checkpointer_tables()
    
    # Get pool for regular operations
    pool = await get_connection_pool()
    return AsyncPostgresSaver(pool)


async def cleanup_pool() -> None:
    """Close the connection pool on shutdown."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
