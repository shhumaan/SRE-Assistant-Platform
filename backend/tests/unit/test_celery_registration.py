"""A worker must know every task the API can queue.

If a task is queued but the worker never imported its module, Celery drops it
as "unregistered". The worker imports the modules in the Celery `include` list
(app/common/celery_app.py). Task modules now live in their domain modules, so
this test fails if someone adds a task module and forgets to add it there.
"""
import ast
from pathlib import Path

from app.common.celery_app import celery_app

APP_DIR = Path(__file__).parents[2] / "app"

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


def _modules_that_define_tasks() -> set[str]:
    found = set()
    for path in APP_DIR.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for dec in node.decorator_list:
                    target = dec.func if isinstance(dec, ast.Call) else dec
                    if isinstance(target, ast.Attribute) and target.attr == "task":
                        rel = path.relative_to(APP_DIR.parent).with_suffix("")
                        found.add(".".join(rel.parts))
    return found


def test_every_task_module_is_in_the_celery_include_list():
    defined = _modules_that_define_tasks()
    assert defined, "no task modules found; the scan is broken"
    included = set(celery_app.conf.include)
    assert defined <= included, (
        f"task modules missing from celery_app include=[...]: {sorted(defined - included)}"
    )
