from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.log import Log


async def create_log(
    db: AsyncSession,
    level: str,
    logger_name: str,
    message: str,
    module: Optional[str] = None,
    function: Optional[str] = None,
    line_number: Optional[int] = None,
    exception_type: Optional[str] = None,
    exception_message: Optional[str] = None,
    stack_trace: Optional[str] = None,
) -> Log:
    log = Log(
        level=level,
        logger_name=logger_name,
        message=message,
        module=module,
        function=function,
        line_number=line_number,
        exception_type=exception_type,
        exception_message=exception_message,
        stack_trace=stack_trace,
        timestamp=datetime.utcnow(),
    )
    db.add(log)
    await db.flush()
    await db.refresh(log)
    return log

