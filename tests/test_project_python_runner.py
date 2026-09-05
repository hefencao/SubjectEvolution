from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "se-python"


def _run_probe(script: Path) -> dict[str, object]:
    env = os.environ.copy()
    env["PYTHONPATH"] = ""
    env["SE_PYTHON"] = sys.executable
    proc = subprocess.run(
        [str(RUNNER), str(script)],
        cwd=ROOT,
        env=env,
        check=True,
        text=True,
        capture_output=True,
    )
    return json.loads(proc.stdout)


def test_source_runner_binds_one_current_worktree_for_se_studies_and_tests(tmp_path: Path) -> None:
    probe = tmp_path / "probe.py"
    probe.write_text(
        "import json, os, pathlib, se\n"
        "import studies.cognition_post_packet_fact_only_migration_composition_preflight_v1.preflight as study\n"
        "import tests.test_subject_vm_addressed_recall_consumer as testmod\n"
        "print(json.dumps({\n"
        "  'se_file': str(pathlib.Path(se.__file__).resolve()),\n"
        "  'study_file': str(pathlib.Path(study.__file__).resolve()),\n"
        "  'test_file': str(pathlib.Path(testmod.__file__).resolve()),\n"
        "  'pythonpath': os.environ.get('PYTHONPATH','').split(':')[:2],\n"
        "}))\n",
        encoding="utf-8",
    )
    result = _run_probe(probe)
    assert Path(str(result["se_file"])).is_relative_to(ROOT / "src")
    assert Path(str(result["study_file"])).is_relative_to(ROOT / "studies")
    assert Path(str(result["test_file"])).is_relative_to(ROOT / "tests")
    assert result["pythonpath"] == [str(ROOT / "src"), str(ROOT)]


def test_make_and_agent_policy_use_the_single_source_runner() -> None:
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    skill = (ROOT / ".agents/skills/subjectevolution-python/SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "PYTHON ?= ./scripts/se-python" in makefile
    assert "PYTHONPATH=src $(PYTHON) -m se.cmd.validate" not in makefile
    assert "subjectevolution-python/SKILL.md" in agents
    assert "Do not use bare `python`" in skill


def test_python_subprocesses_do_not_hardcode_a_bare_interpreter() -> None:
    offenders: list[str] = []
    for base in (ROOT / "src", ROOT / "tests", ROOT / "scripts"):
        for path in base.rglob("*.py"):
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call) or not node.args:
                    continue
                func = node.func
                if not (
                    isinstance(func, ast.Attribute)
                    and isinstance(func.value, ast.Name)
                    and func.value.id == "subprocess"
                    and func.attr in {"run", "Popen", "check_call", "check_output", "call"}
                ):
                    continue
                argv = node.args[0]
                first = None
                if isinstance(argv, (ast.List, ast.Tuple)) and argv.elts:
                    first = argv.elts[0]
                if isinstance(first, ast.Constant) and first.value in {"python", "python3"}:
                    offenders.append(f"{path.relative_to(ROOT)}:{node.lineno}")
    assert offenders == []
