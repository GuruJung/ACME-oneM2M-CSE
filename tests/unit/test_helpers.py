"""Unit tests for various helper classes: OrderedSet, RingBuffer, ThreadSafeCounter,
ACMEIntEnum, MultiDict, PerfTimer, ACMELRUCache.
"""

import time
import threading
import pytest


# ---------------------------------------------------------------------------
# OrderedSet
# ---------------------------------------------------------------------------
from acme.helpers.OrderedSet import OrderedSet


class TestOrderedSet:

    def test_add_unique(self):
        s = OrderedSet()
        s.add("a")
        s.add("b")
        s.add("a")  # duplicate
        assert list(s) == ["a", "b"]

    def test_preserves_order(self):
        s = OrderedSet()
        for item in ["c", "b", "a"]:
            s.add(item)
        assert list(s) == ["c", "b", "a"]

    def test_is_list_subclass(self):
        s = OrderedSet()
        assert isinstance(s, list)

    def test_len(self):
        s = OrderedSet()
        s.add(1)
        s.add(2)
        s.add(1)
        assert len(s) == 2


# ---------------------------------------------------------------------------
# RingBuffer
# ---------------------------------------------------------------------------
from acme.helpers.RingBuffer import RingBuffer


class TestRingBuffer:

    def test_append_and_retrieve(self):
        rb = RingBuffer(3)
        rb.append("a")
        rb.append("b")
        rb.append("c")
        assert rb[0] == "a"
        assert rb[1] == "b"
        assert rb[2] == "c"

    def test_overwrite_oldest(self):
        rb = RingBuffer(3)
        for item in ["a", "b", "c", "d"]:
            rb.append(item)
        # head should now be at index 0, holding "d", overwriting "a"
        assert rb[0] == "d"
        assert rb[1] == "b"
        assert rb[2] == "c"

    def test_head_wraps(self):
        rb = RingBuffer(2)
        rb.append(1)
        assert rb.head == 0
        rb.append(2)
        assert rb.head == 1
        rb.append(3)
        assert rb.head == 0  # wrapped

    def test_nextIndex(self):
        rb = RingBuffer(5)
        assert rb.nextIndex(4) == 0
        assert rb.nextIndex(0) == 1

    def test_out_of_bounds(self):
        rb = RingBuffer(3)
        assert rb[10] is None
        assert rb[-1] is None


# ---------------------------------------------------------------------------
# ThreadSafeCounter
# ---------------------------------------------------------------------------
from acme.helpers.ThreadSafeCounter import ThreadSafeCounter


class TestThreadSafeCounter:

    def test_initial_value(self):
        c = ThreadSafeCounter(10)
        assert c.value() == 10

    def test_increment(self):
        c = ThreadSafeCounter(0)
        assert c.increment() == 1
        assert c.increment(5) == 6

    def test_decrement(self):
        c = ThreadSafeCounter(10)
        assert c.decrement() == 9

    def test_thread_safety(self):
        c = ThreadSafeCounter(0)
        n = 1000

        def _inc():
            for _ in range(n):
                c.increment()

        threads = [threading.Thread(target=_inc) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert c.value() == 4 * n


# ---------------------------------------------------------------------------
# ACMEIntEnum
# ---------------------------------------------------------------------------
from acme.helpers.ACMEIntEnum import ACMEIntEnum


class _TestEnum(ACMEIntEnum):
    Alpha = 1
    Beta = 2
    Gamma = 3


class TestACMEIntEnum:

    def test_has_int(self):
        assert _TestEnum.has(1) is True
        assert _TestEnum.has(99) is False

    def test_has_str(self):
        assert _TestEnum.has("Alpha") is True
        assert _TestEnum.has("Omega") is False

    def test_has_list(self):
        assert _TestEnum.has([1, 2]) is True
        assert _TestEnum.has([1, 99]) is False

    def test_has_tuple(self):
        assert _TestEnum.has((1, 2)) is True

    def test_to_by_name(self):
        assert _TestEnum.to("Beta") == _TestEnum.Beta

    def test_to_insensitive(self):
        assert _TestEnum.to("beta", insensitive=True) == _TestEnum.Beta

    def test_to_unknown(self):
        assert _TestEnum.to("Unknown") is None

    def test_to_tuple(self):
        result = _TestEnum.to(("Alpha", "Gamma"))
        assert result == [_TestEnum.Alpha, _TestEnum.Gamma]

    def test_str(self):
        assert str(_TestEnum.Alpha) == "Alpha"

    def test_int(self):
        assert int(_TestEnum.Beta) == 2


# ---------------------------------------------------------------------------
# MultiDict
# ---------------------------------------------------------------------------
from acme.helpers.MultiDict import MultiDict


class TestMultiDict:

    def test_multiple_values(self):
        md = MultiDict()
        md["key"] = "a"
        md["key"] = "b"
        assert md["key"] == ["a", "b"]

    def test_getOne(self):
        md = MultiDict()
        md["k"] = "first"
        md["k"] = "second"
        assert md.getOne("k") == "first"

    def test_getOne_greedy(self):
        md = MultiDict()
        md["k"] = "first"
        md["k"] = "second"
        val = md.getOne("k", greedy=True)
        assert val == "first"
        assert md.getOne("k") == "second"

    def test_getOne_missing(self):
        md = MultiDict()
        assert md.getOne("missing", default="X") == "X"

    def test_get_flatten(self):
        md = MultiDict()
        md["k"] = "only"
        assert md.get("k", flatten=True) == "only"

    def test_get_greedy(self):
        md = MultiDict()
        md["k"] = "val"
        result = md.get("k", greedy=True)
        assert result == ["val"]
        assert "k" not in md

    def test_init_from_dict(self):
        md = MultiDict({"a": 1, "b": 2})
        assert md.getOne("a") == 1
        assert md.getOne("b") == 2


# ---------------------------------------------------------------------------
# PerfTimer
# ---------------------------------------------------------------------------
from acme.helpers.PerfTimer import perfTimer


class TestPerfTimer:

    def test_measures_time(self):
        elapsed = []
        with perfTimer(lambda ms: elapsed.append(ms)):
            time.sleep(0.02)
        assert len(elapsed) == 1
        assert elapsed[0] >= 15  # at least ~15 ms (conservative)


# ---------------------------------------------------------------------------
# ACMELRUCache
# ---------------------------------------------------------------------------
from acme.helpers.ACMELRUCache import ACMELRUCache


class TestACMELRUCache:

    def test_basic_cache(self):
        cache = ACMELRUCache(maxsize=2)
        cache["a"] = 1
        cache["b"] = 2
        assert cache["a"] == 1
        assert cache["b"] == 2

    def test_eviction(self):
        evicted = []
        cache = ACMELRUCache(maxsize=2, evict=lambda k, v: evicted.append((k, v)))
        cache["a"] = 1
        cache["b"] = 2
        cache["c"] = 3  # should evict "a"
        assert len(evicted) == 1
        assert evicted[0] == ("a", 1)

    def test_lru_order(self):
        evicted = []
        cache = ACMELRUCache(maxsize=2, evict=lambda k, v: evicted.append((k, v)))
        cache["a"] = 1
        cache["b"] = 2
        _ = cache["a"]  # access "a" to make it recently used
        cache["c"] = 3  # should evict "b" (least recently used)
        assert evicted[0] == ("b", 2)
