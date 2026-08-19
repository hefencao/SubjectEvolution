#!/usr/bin/env python3
"""Validate durable project version identity and engineering epoch progression.

The three durable version sources must always agree.  When ``--baseline-ref`` is
provided, shared/operational engineering changes (currently ``src/`` or
``scripts/``) must also advance the project version relative to that baseline.
One accepted engineering/promotion unit may contain multiple commits; the guard
therefore compares the promotion candidate as a whole, not every commit.

Iteration-note retention is deliberately unrelated to version identity.  Active
cross-iteration direction is owned by ``docs/alignment`` + machine state, while
historical/frozen ``docs/迭代`` sources may coexist across versions.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import tomllib
from pathlib import Path

_ENGINEERING_PREFIXES = ("src/", "scripts/")
_SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$")


def package_version(path: Path) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "__version__":
                    value = ast.literal_eval(node.value)
                    if isinstance(value, str):
                        return value
    raise RuntimeError(f"__version__ not found in {path}")


def status_version(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^(?:Version|版本)[：:]\s*\*\*([^*]+)\*\*\s*$", text, flags=re.MULTILINE)
    if not match:
        raise RuntimeError(f"durable project status version not found in {path}")
    return match.group(1).strip()


def _version_tuple(value: str) -> tuple[int, int, int]:
    match = _SEMVER.match(value)
    if not match:
        raise RuntimeError(f"version must be semantic X.Y.Z for progression checks: {value!r}")
    return tuple(int(item) for item in match.groups())  # type: ignore[return-value]


def _git(project: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(("git", *args), cwd=project, text=True, capture_output=True, check=False)
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f"git {' '.join(args)} failed")
    return result


def _baseline_pyproject_version(project: Path, baseline_ref: str) -> str:
    result = _git(project, "show", f"{baseline_ref}:pyproject.toml")
    doc = tomllib.loads(result.stdout)
    return str(doc["project"]["version"])


def _changed_paths(project: Path, baseline_ref: str) -> list[str]:
    # ``baseline...HEAD`` catches committed promotion-unit work.  Working-tree
    # diff + untracked paths keep the same guard useful before the commit.
    values: set[str] = set()
    for args in (
        ("diff", "--name-only", f"{baseline_ref}...HEAD"),
        ("diff", "--name-only"),
        ("diff", "--cached", "--name-only"),
    ):
        result = _git(project, *args)
        values.update(line.strip() for line in result.stdout.splitlines() if line.strip())
    untracked = _git(project, "ls-files", "--others", "--exclude-standard")
    values.update(line.strip() for line in untracked.stdout.splitlines() if line.strip())
    return sorted(values)


def check(project: Path, baseline_ref: str | None = None) -> dict[str, object]:
    project = project.resolve()
    pyproject = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    project_version = str(pyproject["project"]["version"])
    package = package_version(project / "src/se/__init__.py")
    status = status_version(project / "docs/PROJECT_STATUS.md")
    if package != project_version or status != project_version:
        raise RuntimeError(
            "version mismatch: "
            f"pyproject={project_version}, package={package}, status={status}"
        )

    report: dict[str, object] = {
        "passed": True,
        "version": project_version,
        "package_version": package,
        "status_version": status,
        "iteration_docs_checked": False,
        "baseline_ref": baseline_ref,
        "baseline_version": None,
        "engineering_changed_paths": [],
        "engineering_version_advanced": None,
    }
    if baseline_ref is None:
        return report

    baseline_version = _baseline_pyproject_version(project, baseline_ref)
    changed = _changed_paths(project, baseline_ref)
    engineering = [path for path in changed if path.startswith(_ENGINEERING_PREFIXES)]
    advanced = _version_tuple(project_version) > _version_tuple(baseline_version)
    if engineering and not advanced:
        raise RuntimeError(
            "engineering version did not advance for accepted engineering/promotion unit: "
            f"baseline={baseline_ref} version={baseline_version}, current={project_version}, "
            f"engineering_paths={engineering}"
        )
    report.update(
        {
            "baseline_version": baseline_version,
            "engineering_changed_paths": engineering,
            "engineering_version_advanced": advanced if engineering else None,
        }
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--baseline-ref")
    parser.add_argument("--report")
    args = parser.parse_args()
    report = check(Path(args.project), baseline_ref=args.baseline_ref)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        Path(args.report).write_text(text + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
