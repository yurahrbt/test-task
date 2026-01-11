import logging
import sys
import asyncio
from typing import Optional

from .config import settings

# Global ARQ pool (initialized on first use)
_arq_pool = None
_pool_initializing = False


async def get_arq_pool():
    """Get or create ARQ connection pool"""
    global _arq_pool, _pool_initializing
    if _arq_pool is None and not _pool_initializing:
        try:
            from arq import create_pool
            _pool_initializing = True
            _arq_pool = await create_pool(settings.redis_url)
            _pool_initializing = False
        except Exception as e:
            _pool_initializing = False
            print(f"Failed to create ARQ pool: {e}", file=sys.stderr)
            return None
    return _arq_pool


def _enqueue_log_async(log_data: dict) -> None:
    """Enqueue log task to ARQ queue (non-blocking)"""
    async def _enqueue():
        try:
            pool = await get_arq_pool()
            if pool:
                await pool.enqueue_job("save_log_to_db", **log_data)
        except Exception:
            # Silently fail - don't block logging
            pass
    
    # Try to get existing event loop
    try:
        loop = asyncio.get_running_loop()
        # If loop is running, schedule task
        asyncio.create_task(_enqueue())
    except RuntimeError:
        # No running loop, create new one
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(_enqueue())
            else:
                loop.run_until_complete(_enqueue())
        except RuntimeError:
            # No event loop at all, create new one
            asyncio.run(_enqueue())


class DatabaseLogHandler(logging.Handler):
    
    def emit(self, record: logging.LogRecord) -> None:
        try:
            exception_type = None
            exception_message = None
            stack_trace = None
            
            if record.exc_info:
                exception_type = record.exc_info[0].__name__ if record.exc_info[0] else None
                exception_message = str(record.exc_info[1]) if record.exc_info[1] else None
                stack_trace = self.format(record)
            
            log_data = {
                "level": record.levelname,
                "logger_name": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line_number": record.lineno,
                "exception_type": exception_type,
                "exception_message": exception_message,
                "stack_trace": stack_trace,
            }
            
            _enqueue_log_async(log_data)
            
        except Exception:
            # Fallback to stderr if database logging fails
            self.handleError(record)


log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
if settings.debug:
    log_level = logging.DEBUG

logger = logging.getLogger("app")
logger.setLevel(log_level)

logger.handlers.clear()

console_handler = logging.StreamHandler()
console_handler.setLevel(log_level)
console_formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
console_handler.setFormatter(console_formatter)
logger.addHandler(console_handler)

db_handler = DatabaseLogHandler()
db_handler.setLevel(log_level)
logger.addHandler(db_handler)

logger.propagate = False
