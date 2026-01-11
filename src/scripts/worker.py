import sys
from pathlib import Path

src_path = Path(__file__).parent.parent
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from app.core.worker import WorkerSettings

if __name__ == "__main__":
    from arq import run_worker
    run_worker(WorkerSettings)

