"""Manual self-check for app.common.async_run.run_async (needs a real DB).

Run from backend/: python -m scripts.check_async_run
"""
import asyncio

from app.common.async_run import run_async

if __name__ == "__main__":
    # Self-check: two back-to-back run_async calls must each succeed, including a
    # real DB round-trip. Pre-fix, the second call raised "Event loop is closed"
    # (client singletons) or "Future attached to a different loop" (engine pool).
    from sqlalchemy import text

    import app.ingestion.anomaly_monitor as _am
    import app.ingestion.prometheus_client as _pc
    from app.common.database import get_db_context

    async def _touch() -> int:
        assert _pc.get_prometheus_client().client is not None
        async with get_db_context() as db:
            assert (await db.execute(text("SELECT 1"))).scalar() == 1
        return 1

    async def _exhaust_semaphore() -> int:
        # Force every permit to be taken so the next acquire in this call has to
        # actually wait — that's the only path that binds the semaphore's loop.
        mon = _am.get_monitor()
        n = mon.MAX_CONCURRENT_QUERIES

        async def _hold_and_release():
            async with mon._query_semaphore:
                await asyncio.sleep(0)

        await asyncio.gather(*(_hold_and_release() for _ in range(n + 1)))
        return 1

    assert run_async(_touch()) == 1
    assert run_async(_touch()) == 1  # would raise pre-fix
    assert run_async(_exhaust_semaphore()) == 1
    assert run_async(_exhaust_semaphore()) == 1  # would raise pre-fix (stale loop)
    print("async_run self-check OK")

