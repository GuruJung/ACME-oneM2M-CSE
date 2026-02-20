"""
Shared fixtures for ACME oneM2M CSE unit tests.

These tests target pure utility modules that have no dependency on
the running CSE runtime (no Configuration, no CSE singleton, etc.).
"""

import sys
import os
import pytest

# ---------------------------------------------------------------------------
# Ensure the project root is on sys.path so that ``import acme.…`` works
# without requiring ``pip install -e .`` inside the container.
# ---------------------------------------------------------------------------
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


# ---------------------------------------------------------------------------
# RuntimeConstants bootstrap – many utility modules import Constants which
# references RuntimeConstants.  We populate the bare minimum so that pure
# utility function tests can run without starting the full CSE.
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def _bootstrap_runtime_constants():
    """Set RuntimeConstants to sane defaults before every test."""
    from acme.etc.Constants import RuntimeConstants as RC

    RC.cseCsi = "/id-in"
    RC.cseCsiSlash = "/id-in/"
    RC.cseCsiSlashLen = len(RC.cseCsiSlash)
    RC.cseCsiSlashLess = "id-in"
    RC.cseRn = "cse-in"
    RC.cseRi = "ri-cse"
    RC.cseSPid = "//sp.example.com"
    RC.cseSPIDSlashLess = "sp.example.com"
    RC.cseAbsolute = "//sp.example.com/id-in"
    RC.cseAbsoluteSlash = "//sp.example.com/id-in/"
    RC.cseSPRelative = "/id-in"
    RC.cseOriginator = "CAdmin"
    RC.idLength = 10
    yield
