#!/usr/bin/env python3
"""Run one isolated pytest batch without post-session shutdown coupling.

The FULL runner owns process-group cleanup. Some historical tests leave
process/interpreter state that can block pytest/Python shutdown after pytest has
already finalized the session exit status. A try-last session-finish hook exits
with that real status after normal session-finish hooks have run; the outer
runner then kills any remaining descendants in the batch process group.
"""
from __future__ import annotations

import os
import sys

import pytest


class _ExitAfterSessionFinish:
    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(int(exitstatus))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    return int(pytest.main(args, plugins=[_ExitAfterSessionFinish()]))


if __name__ == "__main__":
    code = main()
    # Defensive fallback if pytest returns without invoking session-finish.
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    finally:
        os._exit(code)
