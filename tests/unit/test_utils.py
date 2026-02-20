"""Unit tests for acme.etc.Utils – URL validation, string-to-bool, hashing, etc."""

import pytest

from acme.etc.Utils import (
    strToBool,
    reverseEnumerate,
    isURL,
    isHttpUrl,
    isCoAPUrl,
    isMQTTUrl,
    isWSUrl,
    isAcmeUrl,
    normalizeURL,
    getBasicAuthFromUrl,
    buildBasicAuthUrl,
    hashString,
)


# ---------------------------------------------------------------------------
# strToBool
# ---------------------------------------------------------------------------

class TestStrToBool:

    @pytest.mark.parametrize("val", ["y", "yes", "t", "true", "on", "1", "True", "YES"])
    def test_true_values(self, val):
        assert strToBool(val) is True

    @pytest.mark.parametrize("val", ["n", "no", "f", "false", "off", "0", "False", "NO"])
    def test_false_values(self, val):
        assert strToBool(val) is False

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            strToBool("maybe")


# ---------------------------------------------------------------------------
# reverseEnumerate
# ---------------------------------------------------------------------------

class TestReverseEnumerate:

    def test_basic(self):
        data = ["a", "b", "c"]
        result = list(reverseEnumerate(data))
        assert result == [(2, "c"), (1, "b"), (0, "a")]

    def test_empty(self):
        assert list(reverseEnumerate([])) == []


# ---------------------------------------------------------------------------
# URL helpers
# ---------------------------------------------------------------------------

class TestURLHelpers:

    def test_isURL_http(self):
        assert isURL("http://example.com") is True

    def test_isURL_https(self):
        assert isURL("https://example.com/path") is True

    def test_isURL_coap(self):
        assert isURL("coap://host:5683") is True

    def test_isURL_mqtt(self):
        assert isURL("mqtt://broker:1883") is True

    def test_isURL_ws(self):
        assert isURL("ws://host:8080/ws") is True

    def test_isURL_acme(self):
        assert isURL("acme://internal") is True

    def test_isURL_invalid(self):
        assert isURL("not-a-url") is False
        assert isURL("") is False
        assert isURL(42) is False

    def test_isHttpUrl(self):
        assert isHttpUrl("http://x.com") is True
        assert isHttpUrl("coap://x.com") is False

    def test_isCoAPUrl(self):
        assert isCoAPUrl("coap://x") is True
        assert isCoAPUrl("coaps://x") is True
        assert isCoAPUrl("http://x") is False

    def test_isMQTTUrl(self):
        assert isMQTTUrl("mqtt://broker") is True
        assert isMQTTUrl("mqtts://broker") is True
        assert isMQTTUrl("http://x") is False

    def test_isWSUrl(self):
        assert isWSUrl("ws://x") is True
        assert isWSUrl("wss://x") is True
        assert isWSUrl("http://x") is False

    def test_isAcmeUrl(self):
        assert isAcmeUrl("acme://evt") is True
        assert isAcmeUrl("http://x") is False


# ---------------------------------------------------------------------------
# normalizeURL
# ---------------------------------------------------------------------------

class TestNormalizeURL:

    def test_strips_trailing_slash(self):
        assert normalizeURL("http://x.com/") == "http://x.com"

    def test_strips_multiple_trailing_slashes(self):
        assert normalizeURL("http://x.com///") == "http://x.com"

    def test_no_trailing_slash(self):
        assert normalizeURL("http://x.com") == "http://x.com"

    def test_none(self):
        assert normalizeURL(None) is None

    def test_empty(self):
        assert normalizeURL("") == ""


# ---------------------------------------------------------------------------
# Basic Auth URL helpers
# ---------------------------------------------------------------------------

class TestBasicAuthUrl:

    def test_get_credentials(self):
        url, user, pwd = getBasicAuthFromUrl("http://admin:secret@host:8080/path")
        assert user == "admin"
        assert pwd == "secret"
        assert "admin" not in url
        assert "secret" not in url
        assert "host" in url

    def test_no_credentials(self):
        url, user, pwd = getBasicAuthFromUrl("http://host:8080/path")
        assert user == ""
        assert pwd == ""

    def test_build_url(self):
        result = buildBasicAuthUrl("http://host:8080/path", "admin", "secret")
        assert "admin:secret@" in result


# ---------------------------------------------------------------------------
# hashString
# ---------------------------------------------------------------------------

class TestHashString:

    def test_deterministic(self):
        h1 = hashString("hello", "salt")
        h2 = hashString("hello", "salt")
        assert h1 == h2

    def test_different_input(self):
        h1 = hashString("hello", "salt")
        h2 = hashString("world", "salt")
        assert h1 != h2

    def test_different_salt(self):
        h1 = hashString("hello", "s1")
        h2 = hashString("hello", "s2")
        assert h1 != h2

    def test_returns_hex(self):
        h = hashString("test")
        assert all(c in "0123456789abcdef" for c in h)
