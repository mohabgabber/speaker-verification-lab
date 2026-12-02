from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
import logging
from threading import Lock
from time import monotonic
from uuid import uuid4

from .audio import compare

TTL = 15 * 60
MAX_JOBS = 24
logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="acoustic")
_lock = Lock()
_jobs = {}


@dataclass
class Job:
    owner: str
    created: float
    future: Future


def purge_expired():
    now = monotonic()
    for key in list(_jobs):
        job = _jobs[key]
        if job.future.done() and now - job.created > TTL:
            del _jobs[key]


def enqueue(owner, left, right):
    with _lock:
        purge_expired()
        if len(_jobs) >= MAX_JOBS:
            # Reclaim the oldest completed result before rejecting an active queue.
            completed = [key for key, job in _jobs.items() if job.future.done()]
            if not completed:
                return None
            del _jobs[completed[0]]
        key = uuid4()
        _jobs[key] = Job(owner, monotonic(), _executor.submit(compare, left, right))
        return key


def status(owner, key):
    with _lock:
        purge_expired()
        job = _jobs.get(key)
        if job is None or job.owner != owner:
            return None
    if not job.future.done():
        return {"state": "processing" if job.future.running() else "queued"}
    try:
        return {"state": "ready", "report": job.future.result()}
    except ValueError as exc:
        return {"state": "error", "error": str(exc)}
    except Exception:
        logger.exception("Acoustic comparison failed")
        return {"state": "error", "error": "The comparison could not be completed."}
