"""Unit tests for Auth, Argon2, TOTP, and RBAC enforcement."""

import pytest
import pyotp
from common.auth import (
    hash_password, verify_password, generate_totp_secret, verify_totp_code,
    create_access_token, create_refresh_token, decode_token, check_role_permission
)

def test_password_hashing():
    pwd = "SecurePassword123!"
    hashed = hash_password(pwd)
    assert hashed != pwd
    assert verify_password(pwd, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_totp_verification():
    secret = generate_totp_secret()
    totp = pyotp.TOTP(secret)
    valid_code = totp.now()
    assert verify_totp_code(secret, valid_code) is True
    assert verify_totp_code(secret, "000000") is False

def test_jwt_tokens():
    data = {"sub": "testuser", "role": "examiner"}
    access = create_access_token(data)
    decoded = decode_token(access)
    assert decoded["sub"] == "testuser"
    assert decoded["role"] == "examiner"
    assert decoded["token_type"] == "access"

    refresh = create_refresh_token(data)
    decoded_ref = decode_token(refresh)
    assert decoded_ref["token_type"] == "refresh"

def test_rbac_permissions():
    assert check_role_permission("admin", ["examiner"]) is True
    assert check_role_permission("examiner", ["examiner", "lead_examiner"]) is True
    assert check_role_permission("auditor", ["examiner"]) is False
