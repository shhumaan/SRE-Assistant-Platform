"""A worker must know every task the API can queue.

If a task is queued but the worker never imported its module, Celery drops it
as "unregistered". `app/worker/tasks/__init__.py` imports every task module,
and this test fails if someone adds a task module and forgets that import.
"""
import pkgutil

import app.worker.tasks as tasks_pkg
from app.worker.celery_app import celery_app

EXPECTED = {
    "app.worker.tasks.analysis.analyze_incident",
    "app.worker.tasks.verification.verify_action_task",
    "embed_incident",
    "backfill_missing_embeddings",
    "app.worker.tasks.monitoring.run_anomaly_check",
    "app.worker.tasks.monitoring.run_escalation_check",
}


def test_worker_registers_all_tasks():
    celery_app.loader.import_default_modules()
    missing = EXPECTED - set(celery_app.tasks)
    assert not missing, f"worker would reject these tasks: {sorted(missing)}"


def test_every_task_module_is_imported_by_the_package():
    modules = {m.name for m in pkgutil.iter_modules(tasks_pkg.__path__)}
    exported = set(tasks_pkg.__all__)
    assert modules <= exported, f"task modules not imported in tasks/__init__.py: {sorted(modules - exported)}"
