"""Run a coroutine from a sync Celery task without tripping over stale async clients.

Celery workers are synchronous processes, so each task body calls
``asyncio.run(...)`` — which creates a fresh event loop and closes it when the
coroutine returns. AutoSRE's async clients are module-level singletons:

* ``app.ingestion.prometheus_client._prometheus_client`` — an ``httpx.AsyncClient``
* ``app.common.redis._pool`` — a ``redis.asyncio`` connection pool

Both bind to the event loop that first created them. On the *second* task the
loop is gone, and the next call raises ``RuntimeError: Event loop is closed`` or
``... is bound to a different event loop``.

A fourth singleton hits the same failure mode more subtly:
``app.ingestion.anomaly_monitor._monitor`` holds an ``asyncio.Semaphore`` that
throttles concurrent Prometheus queries. A semaphore only binds to a loop the
first time a caller actually has to *wait* (permits exhausted) — with the
default 5-service demo list and ``MAX_CONCURRENT_QUERIES = 5`` nobody ever
waits, so the bug was invisible. Configure 6+ monitored services and one
service per cycle must wait; it binds the semaphore to whichever loop is
running on the *first* cycle, then every later cycle (a new loop) raises
"bound to a different event loop" — inside ``async with``, before
``_check_service``'s own try/except, so ``asyncio.gather(...,
return_exceptions=True)`` swallows it with no log line at all. Net effect:
the last service in the monitored list gets checked exactly once, ever.

``run_async`` drops those singleton references before ``asyncio.run`` so the
next ``get_*()`` rebuilds them on the loop that is about to run.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable, Coroutine
from typing import Any, TypeVar

_T = TypeVar("_T")

_LOOP_RESET_HOOKS: list[Callable[[], None]] = []


def register_loop_reset(hook: Callable[[], None]) -> Callable[[], None]:
    """Register a function that drops a loop-bound singleton.

    ``run_async`` calls every hook before each ``asyncio.run``. Use it as a
    decorator in the module that owns the singleton.
    """
    _LOOP_RESET_HOOKS.append(hook)
    return hook


def run_async(coro: Coroutine[Any, Any, _T]) -> _T:
    """Reset loop-bound async state, then ``asyncio.run(coro)``.

    Three things outlive a single ``asyncio.run`` and break on the next one:

    * the httpx Prometheus client singleton  -> drop the reference
    * the redis.asyncio pool singleton        -> drop the reference
    * the SQLAlchemy async engine's connection pool, whose connections and their
      internal Futures are bound to the loop that opened them -> ``dispose()`` it
      from *inside* the new loop so the pool rebuilds cleanly. This is what fixed
      "got Future ... attached to a different loop" when the monitor tried to
      write an incident.
    """
    import app.common.redis as _redis

    # ponytail: abandon-and-GC rather than aclose() — we are between event loops
    # and cannot await a clean shutdown here. That orphans ~1 httpx client per
    # task (once/min under Beat); GC plus TCP keepalive reap the sockets. If the
    # worker's task rate grows, move it to a persistent event loop instead.
    _redis._pool = None
    # Domain modules that hold loop-bound singletons (the Prometheus client and
    # the AnomalyMonitor, whose query semaphore lazily binds to whichever loop
    # first has to wait on it) register a reset hook when they are imported.
    # A module that was never imported has no singleton to reset. This keeps
    # app.common free of imports from domain modules.
    for hook in _LOOP_RESET_HOOKS:
        hook()

    async def _with_fresh_engine_pool() -> _T:
        from app.common.database import engine

        await engine.dispose()  # drop connections pooled on a now-dead loop
        try:
            return await coro
        finally:
            # dispose again before this loop closes so nothing is left pooled on
            # a loop the next task can't use (also silences a GC-time
            # "Event loop is closed" from asyncpg cleanup at interpreter exit).
            await engine.dispose()

    return asyncio.run(_with_fresh_engine_pool())

