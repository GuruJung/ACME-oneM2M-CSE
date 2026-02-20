"""Unit tests for acme.etc.IDUtils – ID generation, validation, and conversion."""

import re
import pytest

from acme.etc import IDUtils
from acme.etc.Constants import RuntimeConstants as RC


# ---------------------------------------------------------------------------
# uniqueRI / uniqueID / uniqueRN / uniqueAEI
# ---------------------------------------------------------------------------

class TestUniqueGeneration:

    def test_uniqueRI_has_correct_length(self):
        ri = IDUtils.uniqueRI("")
        assert len(ri) == RC.idLength

    def test_uniqueRI_with_prefix(self):
        ri = IDUtils.uniqueRI("cnt")
        assert ri.startswith("cnt")
        assert len(ri) == 3 + RC.idLength

    def test_uniqueRI_strips_namespace_from_prefix(self):
        ri = IDUtils.uniqueRI("m2m:cnt")
        assert ri.startswith("cnt")
        assert "m2m:" not in ri

    def test_uniqueID_returns_string_of_configured_length(self):
        uid = IDUtils.uniqueID()
        assert isinstance(uid, str)
        assert len(uid) == RC.idLength

    def test_uniqueRN_format(self):
        rn = IDUtils.uniqueRN("myPrefix")
        assert rn.startswith("myPrefix_")
        # prefix + "_" + random id
        assert len(rn) == len("myPrefix_") + RC.idLength

    def test_uniqueRN_strips_namespace(self):
        rn = IDUtils.uniqueRN("m2m:cnt")
        assert rn.startswith("cnt_")

    def test_uniqueAEI_default_prefix(self):
        aei = IDUtils.uniqueAEI()
        assert aei.startswith("S")
        assert len(aei) == 1 + RC.idLength

    def test_uniqueAEI_custom_prefix(self):
        aei = IDUtils.uniqueAEI("C")
        assert aei.startswith("C")


# ---------------------------------------------------------------------------
# noNamespace
# ---------------------------------------------------------------------------

class TestNoNamespace:

    def test_removes_namespace(self):
        assert IDUtils.noNamespace("m2m:cnt") == "cnt"

    def test_no_namespace_returns_as_is(self):
        assert IDUtils.noNamespace("cnt") == "cnt"

    def test_empty_string(self):
        assert IDUtils.noNamespace("") == ""

    def test_namespace_only(self):
        # "m2m:" -> tail after partition is ""
        assert IDUtils.noNamespace("m2m:") == ""


# ---------------------------------------------------------------------------
# isSPRelative / isAbsolute / isCSERelative
# ---------------------------------------------------------------------------

class TestURIClassification:

    def test_isSPRelative_valid(self):
        assert IDUtils.isSPRelative("/id-in/cse-in") is True

    def test_isSPRelative_absolute(self):
        assert IDUtils.isSPRelative("//sp/csi") is False

    def test_isSPRelative_cse_relative(self):
        assert IDUtils.isSPRelative("cse-in") is False

    def test_isSPRelative_none(self):
        assert IDUtils.isSPRelative(None) is False

    def test_isAbsolute_valid(self):
        assert IDUtils.isAbsolute("//sp.example.com/csi") is True

    def test_isAbsolute_sp_relative(self):
        assert IDUtils.isAbsolute("/csi/res") is False

    def test_isAbsolute_none(self):
        assert IDUtils.isAbsolute(None) is False

    def test_isCSERelative_valid(self):
        assert IDUtils.isCSERelative("cse-in/myAE") is True

    def test_isCSERelative_sp_relative(self):
        assert IDUtils.isCSERelative("/id-in/x") is False

    def test_isCSERelative_none(self):
        assert IDUtils.isCSERelative(None) is False


# ---------------------------------------------------------------------------
# toSPRelative / toCSERelative / toAbsolute
# ---------------------------------------------------------------------------

class TestIDConversion:

    def test_toSPRelative_from_cse_relative(self):
        result = IDUtils.toSPRelative("cse-in")
        assert result == "/id-in/cse-in"

    def test_toSPRelative_already_sp(self):
        assert IDUtils.toSPRelative("/id-in/cse-in") == "/id-in/cse-in"

    def test_toSPRelative_from_absolute(self):
        result = IDUtils.toSPRelative("//sp.example.com/id-in/cse-in")
        assert result == "/id-in/cse-in"

    def test_toCSERelative_from_sp(self):
        result = IDUtils.toCSERelative("/id-in/cse-in/myAE")
        assert result == "cse-in/myAE"

    def test_toCSERelative_from_absolute(self):
        # Absolute: //sp/csi/structured... -> strips //sp/ (first 3 elements), keeps csi onwards
        result = IDUtils.toCSERelative("//sp/id-in/cse-in/myAE")
        assert result == "id-in/cse-in/myAE"

    def test_toCSERelative_already_cse_relative(self):
        assert IDUtils.toCSERelative("cse-in") == "cse-in"

    def test_toAbsolute_from_cse_relative(self):
        result = IDUtils.toAbsolute("cse-in/myAE")
        assert result == "//sp.example.com/id-in/cse-in/myAE"

    def test_toAbsolute_from_sp_relative(self):
        result = IDUtils.toAbsolute("/id-in/cse-in/myAE")
        assert result == "//sp.example.com/id-in/cse-in/myAE"

    def test_toAbsolute_already_absolute(self):
        uri = "//sp.example.com/id-in/cse-in"
        assert IDUtils.toAbsolute(uri) == uri


# ---------------------------------------------------------------------------
# isStructured
# ---------------------------------------------------------------------------

class TestIsStructured:

    def test_cse_relative_structured(self):
        assert IDUtils.isStructured("cse-in/myAE") is True

    def test_cse_relative_unstructured(self):
        # a bare ID without slash that is NOT cseRn
        assert IDUtils.isStructured("abcXYZ1234") is False

    def test_cse_relative_cseRn_is_structured(self):
        assert IDUtils.isStructured("cse-in") is True

    def test_sp_relative_structured(self):
        # more than 2 slashes
        assert IDUtils.isStructured("/id-in/cse-in/myAE") is True

    def test_sp_relative_unstructured(self):
        assert IDUtils.isStructured("/id-in/abcXYZ") is False

    def test_absolute_structured(self):
        assert IDUtils.isStructured("//sp.example.com/id-in/cse-in/myAE") is True


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

class TestValidation:

    def test_isValidCSI(self):
        assert IDUtils.isValidCSI("/id-in") is True
        assert IDUtils.isValidCSI("id-in") is False
        assert IDUtils.isValidCSI("/id in") is False  # space

    def test_isValidSPID(self):
        assert IDUtils.isValidSPID("//sp.example.com") is True
        assert IDUtils.isValidSPID("/sp") is False

    def test_isValidAEI_cse_relative(self):
        assert IDUtils.isValidAEI("CmyApp") is True

    def test_isValidAEI_sp_relative(self):
        assert IDUtils.isValidAEI("/id-in/CmyApp") is True

    def test_isValidID_normal(self):
        assert IDUtils.isValidID("abc123") is True

    def test_isValidID_empty(self):
        assert IDUtils.isValidID("") is False

    def test_isValidID_empty_allowed(self):
        assert IDUtils.isValidID("", allowEmpty=True) is True

    def test_isValidPath_simple(self):
        assert IDUtils.isValidPath("cse-in/myAE") is True

    def test_isValidPath_empty(self):
        assert IDUtils.isValidPath("") is False

    def test_hasOnlyUnreserved(self):
        assert IDUtils.hasOnlyUnreserved("abc-def_123.~XY") is True
        assert IDUtils.hasOnlyUnreserved("abc def") is False


# ---------------------------------------------------------------------------
# getIdFromOriginator / originatorToID / csiFromSPRelative / getSPFromID
# ---------------------------------------------------------------------------

class TestOriginatorHelpers:

    def test_getIdFromOriginator_cse_relative(self):
        assert IDUtils.getIdFromOriginator("CmyApp") == "CmyApp"

    def test_getIdFromOriginator_sp_relative(self):
        assert IDUtils.getIdFromOriginator("/id-in/CmyApp") == "id-in"

    def test_getIdFromOriginator_absolute(self):
        # Absolute: //sp/csi/AE-ID -> splits[2] is the SP-ID
        assert IDUtils.getIdFromOriginator("//sp/id-in/CmyApp") == "sp"

    def test_getIdFromOriginator_idOnly(self):
        assert IDUtils.getIdFromOriginator("//sp/id-in/CmyApp", idOnly=True) == "CmyApp"

    def test_originatorToID(self):
        assert IDUtils.originatorToID("/id-in/CmyApp") == "id-in_CmyApp"

    def test_csiFromSPRelative(self):
        assert IDUtils.csiFromSPRelative("/id-in/cse-in") == "/id-in"

    def test_getSPFromID_absolute(self):
        assert IDUtils.getSPFromID("//sp.example.com/id-in/cse") == "sp.example.com"

    def test_getSPFromID_not_absolute(self):
        assert IDUtils.getSPFromID("/id-in/cse") is None


# ---------------------------------------------------------------------------
# localResourceID
# ---------------------------------------------------------------------------

class TestLocalResourceID:

    def test_cse_relative_returned_as_is(self):
        assert IDUtils.localResourceID("cse-in/myAE") == "cse-in/myAE"

    def test_sp_relative_local(self):
        result = IDUtils.localResourceID("/id-in/cse-in/myAE")
        assert result == "cse-in/myAE"

    def test_sp_relative_remote(self):
        assert IDUtils.localResourceID("/other-csi/cse") is None

    def test_absolute_local(self):
        result = IDUtils.localResourceID("//sp.example.com/id-in/cse-in/myAE")
        assert result == "cse-in/myAE"

    def test_absolute_remote(self):
        assert IDUtils.localResourceID("//other-sp/other-csi/cse") is None

    def test_cseCsi_returns_cseRn(self):
        assert IDUtils.localResourceID("/id-in") == "cse-in"
