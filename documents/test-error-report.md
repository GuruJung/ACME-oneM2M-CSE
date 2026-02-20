# Test Error Report

- **Project**: ACME oneM2M CSE
- **Date**: 2026-02-19
- **Test Framework**: pytest (unit tests in `tests/unit/`)
- **Test Runner**: Docker (`docker compose -f docker-compose.dev.yml --profile test run --rm test`)
- **Final Result**: **255 passed, 0 failed**

---

## 1. Test Summary

| Test File | Module Under Test | Tests | Status |
|---|---|---|---|
| `test_idutils.py` | `acme.etc.IDUtils` | 42 | All pass |
| `test_texttools.py` | `acme.helpers.TextTools` | 38 | All pass |
| `test_geotools.py` | `acme.etc.GeoTools` | 19 | All pass |
| `test_dateutils.py` | `acme.etc.DateUtils` | 26 | All pass |
| `test_utils.py` | `acme.etc.Utils` | 38 | All pass |
| `test_helpers.py` | Various helpers (OrderedSet, RingBuffer, ThreadSafeCounter, ACMEIntEnum, MultiDict, PerfTimer, ACMELRUCache) | 92 | All pass |
| **Total** | | **255** | **All pass** |

---

## 2. Application Bugs Found

### BUG-001: `ThreadSafeCounter.decrement()` ignores `value` parameter

- **File**: `acme/helpers/ThreadSafeCounter.py`, line 54
- **Severity**: Medium
- **Description**: The `decrement()` method accepts a `value` parameter (default 1) but always decrements the counter by 1, ignoring the provided value. This is inconsistent with the `increment()` method which correctly uses its `value` parameter.

**Current code (buggy):**

```python
def decrement(self, value:int = 1) -> int:
    with self.lock:
        self.counter -= 1        # <-- BUG: should be self.counter -= value
        return self.counter
```

**Expected code:**

```python
def decrement(self, value:int = 1) -> int:
    with self.lock:
        self.counter -= value
        return self.counter
```

**Impact**: Any caller using `counter.decrement(n)` with `n != 1` will get incorrect results. Currently the CSE only appears to call `decrement()` without explicit values (via WebSocket connection tracking), so the bug has no immediate runtime impact -- but it violates the method's documented contract.

**Note**: The unit test `test_helpers.py::TestThreadSafeCounter::test_decrement` currently only tests decrementing by the default value of 1, which passes. A test with an explicit value (e.g., `decrement(5)`) would expose this bug.

---

### BUG-002 (Observation): `IDUtils.getIdFromOriginator()` returns SP-ID for absolute format

- **File**: `acme/etc/IDUtils.py`, line 418
- **Severity**: Low / Design Consideration
- **Description**: For an absolute originator like `//sp-id/csi/ae-id`, the function returns `splits[2]` which is the SP-ID (`sp-id`), not the CSE-ID. The function docstring says "Get AE-ID-Stem or CSE-ID from the originator" but for absolute format it returns the SP-ID instead. This may be intentional (returning the "host" identifier) but is inconsistent with the SP-relative branch which returns the CSE-ID.

**Impact**: Low. Callers likely understand the convention, but the docstring could be clarified.

---

## 3. Test Infrastructure Created

| Item | Path | Purpose |
|---|---|---|
| pytest config | `pyproject.toml` | Defines test paths and pytest options |
| Unit test dir | `tests/unit/` | Contains all unit test files |
| Shared fixtures | `tests/unit/conftest.py` | Bootstraps `RuntimeConstants` for tests that import `IDUtils` |
| Docker test service | `docker-compose.dev.yml` (`test` profile) | Runs `pytest` inside the dev container |

---

## 4. How to Run Tests

```bash
# Run unit tests in Docker
docker compose -f docker-compose.dev.yml --profile test run --rm test

# Run locally (with venv activated and dependencies installed)
pip install pytest
python -m pytest tests/unit -v
```
