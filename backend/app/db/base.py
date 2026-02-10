"""
Database Configuration Module
==============================
Manages database connections, sessions, and base model class.

Why AsyncIO with SQLAlchemy:
- FastAPI is async-first framework → async database for optimal performance
- Non-blocking I/O → server can handle more concurrent requests
- Better resource utilization compared to sync database

Architecture Pattern:
- Async engine: Manages database connection pool
- Async session: Handles transactions
- Dependency injection: Provides sessions to route handlers

When to use:
- Import Base for all database models
- Use get_db dependency in route handlers
- Call init_db on application startup
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import settings


# =============================================================================
# Database Engine Configuration
# =============================================================================
# Why async engine: Non-blocking database operations
# Why connection pooling: Reuse connections instead of creating new ones
#
# Connection Pool explained:
# - Pre-creates database connections
# - Reuses them across requests (faster than creating new)
# - Limits total connections (prevents overwhelming database)
# - Handles connection lifecycle automatically
engine = create_async_engine(
    settings.DATABASE_URL,
    
    # Pool configuration for production
    # Why these settings:
    # - pool_size: Number of connections kept open
    # - max_overflow: Extra connections when pool is full
    # - pool_pre_ping: Test connection before using (detect stale connections)
    poolclass=QueuePool if not settings.is_development else NullPool,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,  # Verify connections before use
    
    # Echo SQL queries in development for debugging
    # Never enable in production (performance impact + security)
    echo=settings.is_development,
    
    # Connection arguments
    connect_args={
        # Timeout for establishing connection
        "timeout": 30,
        # Statement timeout (prevent long-running queries)
        "command_timeout": 60,
    } if not settings.DATABASE_URL.startswith("sqlite") else {},
    
    # JSON serialization for JSONB columns
    json_serializer=lambda obj: obj,
    
    # Future=True for SQLAlchemy 2.0 style
    future=True,
)


# =============================================================================
# Session Factory
# =============================================================================
# Why session factory: Creates new sessions per request
# Why async_sessionmaker: Type-safe async session creation
#
# Session lifecycle:
# 1. Request arrives
# 2. get_db() creates session
# 3. Route handler uses session
# 4. Session commits or rolls back
# 5. Session closes automatically
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    
    # Don't expire objects after commit
    # Why: Prevents lazy loading issues after commit
    expire_on_commit=False,
    
    # Autocommit=False: Explicit transaction control
    # Why: Better error handling, can rollback on errors
    autocommit=False,
    
    # Autoflush=False: Manual control over when to flush
    # Why: Better performance, flush only when needed
    autoflush=False,
)


# =============================================================================
# Base Model Class
# =============================================================================
# All database models inherit from this
# Provides common functionality for all models
Base = declarative_base()


# =============================================================================
# Database Session Dependency
# =============================================================================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides database sessions.
    
    How it works:
    1. Creates new session for each request
    2. Yields session to route handler
    3. Commits transaction if successful
    4. Rolls back if exception occurs
    5. Closes session when done
    
    Why dependency injection:
    - Automatic session management
    - Clean separation of concerns
    - Easy testing (can mock the session)
    - Ensures sessions are always closed
    
    Usage in route handlers:
        @router.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            # Use db here
            users = await db.execute(select(User))
            return users.scalars().all()
    
    Transaction handling:
    - Explicit commits for write operations
    - Automatic rollback on exceptions
    - Connection returned to pool on close
    
    Error handling:
    - Database errors propagate to route handler
    - Session always closes (finally block)
    - Connection pool handles reconnection
    """
    async with AsyncSessionLocal() as session:
        try:
            # Yield session to the route handler
            # Everything after 'yield' runs after the handler completes
            yield session
            
            # Commit the transaction if no errors occurred
            # Why explicit commit: Better control over transactions
            await session.commit()
            
        except Exception as e:
            # Rollback on any error
            # Why: Ensures database consistency
            # When: Any exception in route handler
            await session.rollback()
            
            # Re-raise the exception for FastAPI to handle
            raise e
            
        finally:
            # Always close the session
            # Why: Return connection to pool, prevent connection leaks
            # When: After every request, success or failure
            await session.close()


# =============================================================================
# Database Initialization
# =============================================================================
async def init_db() -> None:
    """
    Initialize database tables.
    
    How it works:
    1. Connects to database
    2. Creates all tables defined in models
    3. Skips existing tables (doesn't drop)
    
    When to call:
    - Application startup (in main.py)
    - Initial database setup
    - Development environment
    
    Production note:
    - Don't use in production (use Alembic migrations instead)
    - This is for development/testing only
    - Alembic provides version control for schema changes
    
    Why async:
    - Consistent with async database operations
    - Non-blocking initialization
    
    Usage:
        # In main.py startup event
        @app.on_event("startup")
        async def startup():
            await init_db()
    """
    async with engine.begin() as conn:
        # Create all tables defined in Base.metadata
        # metadata.create_all() finds all models inheriting from Base
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    Close database connections gracefully.
    
    Why needed:
    - Clean shutdown prevents connection warnings
    - Ensures all pending transactions are completed
    - Returns connections to pool properly
    
    When to call:
    - Application shutdown (in main.py)
    - Testing teardown
    
    Usage:
        @app.on_event("shutdown")
        async def shutdown():
            await close_db()
    """
    # Dispose of the connection pool
    # Why: Closes all pooled connections
    # When: Application shutdown
    await engine.dispose()


# =============================================================================
# Database Health Check
# =============================================================================
async def check_db_connection() -> bool:
    """
    Check if database connection is healthy.
    
    Why needed:
    - Health check endpoints
    - Startup verification
    - Monitoring systems
    
    How it works:
    1. Attempts to execute simple query
    2. Returns True if successful
    3. Returns False if connection fails
    
    Usage:
        @app.get("/health")
        async def health_check():
            db_healthy = await check_db_connection()
            return {"database": "healthy" if db_healthy else "unhealthy"}
    
    When to use:
    - /health endpoint for load balancers
    - Kubernetes readiness/liveness probes
    - Monitoring dashboards
    """
    try:
        async with engine.begin() as conn:
            # Execute simple query to test connection
            await conn.execute("SELECT 1")
        return True
    except Exception:
        return False
