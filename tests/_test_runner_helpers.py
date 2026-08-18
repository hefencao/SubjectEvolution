from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

def runner_module():
    scripts = ROOT / "scripts"
    path = scripts / "run_test_shards.py"
    spec = importlib.util.spec_from_file_location("run_test_shards", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(scripts))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module

def write_test_project(root: Path, name: str, body: str) -> Path:
    project = root / name
    tests = project / "tests"
    tests.mkdir(parents=True)
    (tests / "test_case.py").write_text(body, encoding="utf-8")
    return project
