"""The version must be the same everywhere. `scripts/version.py` is the tool."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "version.py"

pytestmark = pytest.mark.skipif(
    not SCRIPT.exists(),
    reason="repository root files are not present (for example inside the backend Docker image)",
)


def _load():
    spec = importlib.util.spec_from_file_location("autosre_version_tool", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_all_version_strings_agree(capsys):
    """Fails if VERSION, pyproject.toml, config.py, package.json,
    package-lock.json and CHANGELOG.md disagree. Fix: python3 scripts/version.py check"""
    tool = _load()
    code = tool.check()
    out = capsys.readouterr().out
    assert code == 0, out


def test_backend_reports_the_released_version():
    from app.common.config import settings

    assert settings.app_version == _load().read_version()
