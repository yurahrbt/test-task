import asyncio
import logging
from typing import Optional
from arq import create_pool, ArqRedis
from arq.worker import Worker
from .tasks import WorkerSettings

logger = logging.getLogger(__name__)


class WorkerManager:
    """Manages ARQ worker lifecycle within FastAPI application"""

    def __init__(self):
        self.worker_task: Optional[asyncio.Task] = None
        self.redis_pool: Optional[ArqRedis] = None
        self.is_running = False

    async def start_worker(self) -> None:
        """Start ARQ worker in background task"""
        if self.is_running:
            logger.warning("Worker is already running")
            return

        try:
            # Create Redis connection pool
            self.redis_pool = await create_pool(WorkerSettings.redis_settings)

            # Create worker instance
            worker = Worker(
                redis_pool=self.redis_pool,
                functions=WorkerSettings.functions,
                cron_jobs=WorkerSettings.cron_jobs,
                burst=False,  # Run continuously
            )

            # Start worker in background task
            self.worker_task = asyncio.create_task(self._run_worker(worker))
            self.is_running = True

            logger.info("ARQ worker started successfully")

        except Exception as e:
            logger.error(f"Failed to start ARQ worker: {e}")
            raise

    async def stop_worker(self) -> None:
        """Stop ARQ worker gracefully"""
        if not self.is_running:
            return

        try:
            # Cancel worker task
            if self.worker_task and not self.worker_task.done():
                self.worker_task.cancel()
                try:
                    await self.worker_task
                except asyncio.CancelledError:
                    pass

            # Close Redis connection
            if self.redis_pool:
                await self.redis_pool.close()

            self.is_running = False
            logger.info("ARQ worker stopped successfully")

        except Exception as e:
            logger.error(f"Error stopping ARQ worker: {e}")

    async def _run_worker(self, worker: Worker) -> None:
        """Run worker continuously"""
        try:
            await worker.run()
        except asyncio.CancelledError:
            logger.info("Worker task cancelled")
        except Exception as e:
            logger.error(f"Worker error: {e}")
            raise

    async def health_check(self) -> bool:
        """Check if worker is healthy"""
        if not self.is_running:
            return False

        try:
            if self.redis_pool:
                await self.redis_pool.ping()
                return True
        except Exception as e:
            logger.error(f"Worker health check failed: {e}")

        return False


worker_manager = WorkerManager()
