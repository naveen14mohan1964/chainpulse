"""
Unit tests for Authentication and Access Control module
"""
import pytest
from app.auth import authenticate_user, USERS, _hash_pw


def test_valid_user_authentication():
    assert authenticate_user("admin", "psiog2026") is True
    assert authenticate_user("planner", "planner123") is True
    assert authenticate_user("analyst", "analyst123") is True


def test_case_insensitive_username():
    assert authenticate_user("ADMIN", "psiog2026") is True
    assert authenticate_user("  Planner  ", "planner123") is True


def test_invalid_credentials():
    assert authenticate_user("admin", "wrong_password") is False
    assert authenticate_user("nonexistent_user", "password123") is False
    assert authenticate_user("", "") is False


def test_password_hashing_consistency():
    hash1 = _hash_pw("test_password")
    hash2 = _hash_pw("test_password")
    hash3 = _hash_pw("other_password")
    assert hash1 == hash2
    assert hash1 != hash3
    assert len(hash1) == 64  # SHA-256 output length
