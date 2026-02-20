"""Unit tests for acme.etc.DateUtils – date/time conversion, cron matching, etc."""

import time
import pytest
from datetime import datetime, timezone, timedelta

from acme.etc.DateUtils import (
    toISO8601Date,
    fromISO8601Date,
    fromDuration,
    toDuration,
    rfc1123Date,
    utcTime,
    utcDatetime,
    getResourceDate,
    fromAbsRelTimestamp,
    timeUntilTimestamp,
    isodateDelta,
    waitFor,
    cronMatchesTimestamp,
    cronInPeriod,
)


# ---------------------------------------------------------------------------
# toISO8601Date / fromISO8601Date
# ---------------------------------------------------------------------------

class TestISO8601:

    def test_float_to_iso_compact(self):
        ts = datetime(2025, 1, 15, 12, 30, 45, 123456, tzinfo=timezone.utc).timestamp()
        result = toISO8601Date(ts)
        assert result.startswith("20250115T123045,")

    def test_float_to_iso_readable(self):
        ts = datetime(2025, 1, 15, 12, 30, 45, 0, tzinfo=timezone.utc).timestamp()
        result = toISO8601Date(ts, readable=True)
        assert "2025-01-15T12:30:45" in result

    def test_datetime_to_iso(self):
        dt = datetime(2025, 6, 1, 0, 0, 0, tzinfo=timezone.utc)
        result = toISO8601Date(dt)
        assert result.startswith("20250601T000000")

    def test_fromISO8601Date(self):
        dt = fromISO8601Date("2025-01-15T12:30:45")
        assert dt.year == 2025
        assert dt.month == 1
        assert dt.hour == 12


# ---------------------------------------------------------------------------
# fromDuration / toDuration
# ---------------------------------------------------------------------------

class TestDuration:

    def test_iso_period(self):
        assert fromDuration("PT60S") == 60.0

    def test_iso_hours(self):
        assert fromDuration("PT1H") == 3600.0

    def test_ms_string(self):
        assert fromDuration("5000") == 5.0  # 5000 ms = 5 s

    def test_ms_disallowed(self):
        with pytest.raises(Exception):
            fromDuration("5000", allowMS=False)

    def test_invalid_duration(self):
        with pytest.raises(Exception):
            fromDuration("not-a-duration", allowMS=False)

    def test_toDuration_round_trip(self):
        dur = toDuration(3600.0)
        assert "PT" in dur
        # Should parse back to roughly 3600 s
        assert fromDuration(dur) == pytest.approx(3600.0, abs=1)


# ---------------------------------------------------------------------------
# rfc1123Date
# ---------------------------------------------------------------------------

class TestRfc1123Date:

    def test_returns_string(self):
        result = rfc1123Date()
        assert isinstance(result, str)
        assert "GMT" in result

    def test_specific_time(self):
        # epoch 0 = Thu, 01 Jan 1970 00:00:00 GMT
        result = rfc1123Date(0)
        assert "01 Jan 1970" in result


# ---------------------------------------------------------------------------
# utcTime / utcDatetime / getResourceDate
# ---------------------------------------------------------------------------

class TestUtcHelpers:

    def test_utcTime_is_recent(self):
        now = utcTime()
        assert abs(now - time.time()) < 2

    def test_utcDatetime_timezone(self):
        dt = utcDatetime()
        assert dt.tzinfo is not None

    def test_getResourceDate(self):
        result = getResourceDate()
        assert "T" in result

    def test_getResourceDate_offset(self):
        r1 = getResourceDate(0)
        r2 = getResourceDate(3600)
        # r2 should be roughly 1 hour later
        assert r1 != r2


# ---------------------------------------------------------------------------
# fromAbsRelTimestamp
# ---------------------------------------------------------------------------

class TestFromAbsRelTimestamp:

    def test_iso_absolute(self):
        ts = fromAbsRelTimestamp("20250115T120000,000000")
        assert ts > 0

    def test_period_relative(self):
        before = utcTime()
        ts = fromAbsRelTimestamp("PT10S")
        # Should be ~10 seconds in the future from "now"
        assert ts >= before + 9

    def test_invalid_returns_default(self):
        assert fromAbsRelTimestamp("garbage", default=-1.0) == -1.0


# ---------------------------------------------------------------------------
# timeUntilTimestamp / isodateDelta
# ---------------------------------------------------------------------------

class TestTimeDelta:

    def test_timeUntilTimestamp_future(self):
        future = utcTime() + 100
        assert timeUntilTimestamp(future) > 0

    def test_timeUntilTimestamp_past(self):
        past = utcTime() - 100
        assert timeUntilTimestamp(past) < 0

    def test_isodateDelta(self):
        now = utcTime()
        dt_str = toISO8601Date(now, readable=True)
        delta = isodateDelta(dt_str, now)
        assert delta is not None
        assert abs(delta) < 2  # should be ~0

    def test_isodateDelta_invalid(self):
        assert isodateDelta("not-a-date") is None


# ---------------------------------------------------------------------------
# waitFor
# ---------------------------------------------------------------------------

class TestWaitFor:

    def test_immediate_true(self):
        result = waitFor(1.0, condition=lambda: True)
        assert result is True

    def test_timeout_false(self):
        result = waitFor(0.05, condition=lambda: False, latency=0.01)
        assert result is False

    def test_no_condition_returns_false(self):
        result = waitFor(0.01)
        assert result is False

    def test_negative_timeout(self):
        assert waitFor(-1.0) is False

    def test_non_callable_condition(self):
        assert waitFor(0.01, condition="not-callable") is False


# ---------------------------------------------------------------------------
# cronMatchesTimestamp
# ---------------------------------------------------------------------------

class TestCronMatchesTimestamp:

    def test_all_wildcard(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)
        assert cronMatchesTimestamp("* * * * * * *", dt) is True

    def test_specific_match(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)  # Sunday = 0
        # sec=0  min=30  hour=10  day=15  month=6  dow=0  year=2025
        assert cronMatchesTimestamp("0 30 10 15 6 0 2025", dt) is True

    def test_specific_no_match(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)
        assert cronMatchesTimestamp("0 0 0 1 1 * 2020", dt) is False

    def test_range(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)
        assert cronMatchesTimestamp("0 25-35 * * * * *", dt) is True

    def test_step(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)
        assert cronMatchesTimestamp("0 */10 * * * * *", dt) is True  # 30 % 10 == 0

    def test_invalid_element_count(self):
        with pytest.raises(ValueError):
            cronMatchesTimestamp("* * *", datetime.now(timezone.utc))

    def test_invalid_element_format(self):
        with pytest.raises(ValueError):
            cronMatchesTimestamp("abc * * * * * *", datetime.now(timezone.utc))

    def test_comma_list(self):
        dt = datetime(2025, 6, 15, 10, 30, 0, tzinfo=timezone.utc)
        assert cronMatchesTimestamp("0 15,30,45 * * * * *", dt) is True


# ---------------------------------------------------------------------------
# cronInPeriod
# ---------------------------------------------------------------------------

class TestCronInPeriod:

    def test_matches_within_period(self):
        start = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(2025, 1, 1, 0, 5, 0, tzinfo=timezone.utc)
        matched, ts = cronInPeriod("0 3 0 * * * *", start, end)
        assert matched is True
        assert ts.minute == 3

    def test_no_match(self):
        start = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(2025, 1, 1, 0, 2, 0, tzinfo=timezone.utc)
        matched, ts = cronInPeriod("0 30 12 * * * *", start, end)
        assert matched is False

    def test_end_before_start_raises(self):
        start = datetime(2025, 1, 2, tzinfo=timezone.utc)
        end = datetime(2025, 1, 1, tzinfo=timezone.utc)
        with pytest.raises(ValueError):
            cronInPeriod("* * * * * * *", start, end)
