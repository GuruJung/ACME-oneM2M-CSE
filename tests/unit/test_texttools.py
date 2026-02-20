"""Unit tests for acme.helpers.TextTools – JSON, XPath, soundex, matching, etc."""

import json
import pytest

from acme.helpers.TextTools import (
    removeCommentsFromJSON,
    flattenJSON,
    findXPath,
    setXPath,
    isNumber,
    soundex,
    soundsLike,
    toHex,
    isBase64,
    limitLines,
    simpleMatch,
)


# ---------------------------------------------------------------------------
# removeCommentsFromJSON
# ---------------------------------------------------------------------------

class TestRemoveCommentsFromJSON:

    def test_removes_single_line_comment(self):
        data = '{"a": 1} // this is a comment'
        result = removeCommentsFromJSON(data)
        assert json.loads(result) == {"a": 1}

    def test_removes_hash_comment(self):
        data = '{"a": 1} # hash comment'
        result = removeCommentsFromJSON(data)
        assert json.loads(result) == {"a": 1}

    def test_removes_multi_line_comment(self):
        data = '{"a": /* comment */ 1}'
        result = removeCommentsFromJSON(data)
        assert json.loads(result) == {"a": 1}

    def test_preserves_url_in_string(self):
        data = '{"url": "http://not.comment.com"}'
        result = removeCommentsFromJSON(data)
        assert json.loads(result) == {"url": "http://not.comment.com"}

    def test_removes_semicolon_comment(self):
        data = '{"a": 1} ;; a comment'
        result = removeCommentsFromJSON(data)
        assert json.loads(result) == {"a": 1}


# ---------------------------------------------------------------------------
# flattenJSON
# ---------------------------------------------------------------------------

class TestFlattenJSON:

    def test_flatten_dict(self):
        result = flattenJSON({"a": 1, "b": 2})
        parsed = json.loads(result)
        assert parsed == {"a": 1, "b": 2}

    def test_flatten_string(self):
        data = '  { "a" : 1 } '
        result = flattenJSON(data)
        assert '"a"' in result
        # Should not contain leading/trailing whitespace chunks
        assert result == result.strip()


# ---------------------------------------------------------------------------
# findXPath
# ---------------------------------------------------------------------------

class TestFindXPath:

    def test_simple_key(self):
        assert findXPath({"a": 1}, "a") == 1

    def test_nested_key(self):
        d = {"a": {"b": {"c": 42}}}
        assert findXPath(d, "a/b/c") == 42

    def test_missing_key(self):
        assert findXPath({"a": 1}, "b") is None

    def test_missing_key_default(self):
        assert findXPath({"a": 1}, "b", default="X") == "X"

    def test_array_index(self):
        d = {"items": [10, 20, 30]}
        assert findXPath(d, "items/{1}") == 20

    def test_array_collect(self):
        d = {"items": [{"n": "a"}, {"n": "b"}]}
        assert findXPath(d, "items/{}/n") == ["a", "b"]

    def test_wildcard_key(self):
        d = {"m2m:cnt": {"rn": "myCnt"}}
        assert findXPath(d, "{*}/rn") == "myCnt"

    def test_empty_key(self):
        assert findXPath({"a": 1}, "") is None

    def test_none_dict(self):
        assert findXPath(None, "a") is None

    def test_direct_key_match(self):
        d = {"a/b": 99, "a": {"b": 1}}
        assert findXPath(d, "a/b") == 99  # direct key match takes priority


# ---------------------------------------------------------------------------
# setXPath
# ---------------------------------------------------------------------------

class TestSetXPath:

    def test_set_simple(self):
        d = {}
        setXPath(d, "a", 1)
        assert d == {"a": 1}

    def test_set_nested(self):
        d = {}
        setXPath(d, "a/b/c", 42)
        assert d["a"]["b"]["c"] == 42

    def test_overwrite_false(self):
        d = {"a": 1}
        setXPath(d, "a", 2, overwrite=False)
        assert d["a"] == 1

    def test_overwrite_true(self):
        d = {"a": 1}
        setXPath(d, "a", 2, overwrite=True)
        assert d["a"] == 2

    def test_delete(self):
        d = {"a": 1, "b": 2}
        setXPath(d, "a", delete=True)
        assert "a" not in d

    def test_set_in_list(self):
        d = {"items": [10, 20, 30]}
        setXPath(d, "items/{1}", 99)
        assert d["items"][1] == 99

    def test_delete_from_list(self):
        d = {"items": [10, 20, 30]}
        setXPath(d, "items/{1}", delete=True)
        assert d["items"] == [10, 30]


# ---------------------------------------------------------------------------
# isNumber
# ---------------------------------------------------------------------------

class TestIsNumber:

    def test_integer_string(self):
        assert isNumber("42") is True

    def test_float_string(self):
        assert isNumber("3.14") is True

    def test_negative(self):
        assert isNumber("-5") is True

    def test_non_number(self):
        assert isNumber("hello") is False

    def test_bool_is_not_number(self):
        assert isNumber(True) is False
        assert isNumber(False) is False

    def test_none(self):
        assert isNumber(None) is False


# ---------------------------------------------------------------------------
# soundex / soundsLike
# ---------------------------------------------------------------------------

class TestSoundex:

    def test_basic(self):
        assert soundex("Robert") == "R163"

    def test_empty(self):
        assert soundex("") == ""

    def test_same_soundex(self):
        assert soundex("Robert") == soundex("Rupert")

    def test_soundsLike(self):
        assert soundsLike("Robert", "Rupert") is True

    def test_not_soundsLike(self):
        assert soundsLike("Robert", "Mango") is False


# ---------------------------------------------------------------------------
# toHex
# ---------------------------------------------------------------------------

class TestToHex:

    def test_empty_bytes(self):
        assert toHex(b"") == ""

    def test_none(self):
        assert toHex(None) == ""

    def test_short_bytes(self):
        result = toHex(b"\x00\x01\x02")
        assert "0x00000000" in result
        assert "00 01 02" in result

    def test_binary_mode(self):
        result = toHex(b"\xff", toBinary=True)
        assert "11111111" in result


# ---------------------------------------------------------------------------
# isBase64
# ---------------------------------------------------------------------------

class TestIsBase64:

    def test_valid(self):
        assert isBase64("SGVsbG8=") is True

    def test_invalid(self):
        assert isBase64("!!!") is False

    def test_empty(self):
        assert isBase64("") is True  # empty decodes to b''


# ---------------------------------------------------------------------------
# limitLines
# ---------------------------------------------------------------------------

class TestLimitLines:

    def test_within_limit(self):
        text = "line1\nline2"
        assert limitLines(text, 5) == text

    def test_exceeds_limit(self):
        text = "L1\nL2\nL3\nL4\nL5"
        result = limitLines(text, 2)
        assert result == "L1\nL2\n..."

    def test_custom_continuation(self):
        text = "A\nB\nC"
        result = limitLines(text, 1, cont="[more]")
        assert result == "A\n[more]"


# ---------------------------------------------------------------------------
# simpleMatch
# ---------------------------------------------------------------------------

class TestSimpleMatch:

    def test_exact(self):
        assert simpleMatch("hello", "hello") is True

    def test_question_mark(self):
        assert simpleMatch("hello", "h?llo") is True
        assert simpleMatch("hello", "h?lo") is False

    def test_star(self):
        assert simpleMatch("hello", "*lo") is True
        assert simpleMatch("hello", "hel*") is True
        assert simpleMatch("hello", "*") is True
        assert simpleMatch("hello", "h*o") is True

    def test_plus(self):
        assert simpleMatch("hello", "h+o") is True
        assert simpleMatch("ho", "h+o") is False  # + needs at least 1

    def test_escape(self):
        assert simpleMatch("h*llo", "h\\*llo") is True

    def test_ignore_case(self):
        assert simpleMatch("Hello", "hello", ignoreCase=True) is True
        assert simpleMatch("Hello", "hello", ignoreCase=False) is False

    def test_empty(self):
        assert simpleMatch("", "") is True
        assert simpleMatch("a", "") is False
        assert simpleMatch("", "a") is False

    def test_none(self):
        assert simpleMatch(None, "a") is False
        assert simpleMatch("a", None) is False
