#!/usr/bin/env python3
"""Run one pytest batch and exit without interpreter-shutdown coupling.

The outer FULL runner owns process-group cleanup.  Some historical tests leave
non-daemon interpreter state after pytest has already completed and returned a
real result; using os._exit after flushing preserves that result while allowing
the outer runner to clean any remaining descendants deterministically.
"""
from __future__ import annotations

import os
import sys

import pytest


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    return int(pytest.main(args))


if __name__ == "__main__":
    code = main()
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    finally:
        os._exit(code)
