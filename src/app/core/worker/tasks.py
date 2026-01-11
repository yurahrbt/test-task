from arq import cron
from arq.connections import RedisSettings
from app.core.config import settings
from app.core.db import AsyncSessionLocal
from app.crud.log import create_log


async def save_log_to_db(
    ctx,
    level: str,
    logger_name: str,
    message: str,
    module: str = None,
    function: str = None,
    line_number: int = None,
    exception_type: str = None,
    exception_message: str = None,
    stack_trace: str = None,
) -> None:

    try:
        async with AsyncSessionLocal() as session:
            await create_log(
                db=session,
                level=level,
                logger_name=logger_name,
                message=message,
                module=module,
                function=function,
                line_number=line_number,
                exception_type=exception_type,
                exception_message=exception_message,
                stack_trace=stack_trace,
            )
            await session.commit()
    except Exception as e:
        print(f"Failed to save log to database: {e}")


class WorkerSettings:
    """ARQ worker settings"""
    redis_settings = RedisSettings(
        host=settings.redis_host,
        port=settings.redis_port,
        database=settings.redis_db,
        password=settings.redis_password if settings.redis_password else None,
    )
    functions = [save_log_to_db]
    cron_jobs = []

