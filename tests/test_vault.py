"""Unit tests for the credential vault."""
import pytest
from src.security.vault import CredentialVault


def test_store_and_retrieve():
    v = CredentialVault()
    v.store("amazon_email", "user@example.com")
    assert v.retrieve("amazon_email") == "user@example.com"


def test_ciphertext_is_not_plaintext():
    v = CredentialVault()
    v.store("amazon_password", "mysecretpassword")
    ct = v._store["amazon_password"]
    # Ciphertext must not contain the plaintext
    assert b"mysecretpassword" not in ct


def test_different_keys_per_instance():
    v1 = CredentialVault()
    v2 = CredentialVault()
    v1.store("x", "hello")
    v2.store("x", "hello")
    # Same plaintext, different keys → different ciphertexts
    assert v1._store["x"] != v2._store["x"]


def test_retrieve_missing_returns_none():
    v = CredentialVault()
    assert v.retrieve("nonexistent") is None


def test_wipe_clears_all():
    v = CredentialVault()
    v.store("amazon_email", "a@b.com")
    v.store("amazon_password", "pass123")
    v.wipe()
    assert v.retrieve("amazon_email") is None
    assert v.retrieve("amazon_password") is None
    assert len(v._store) == 0


def test_masked_email():
    v = CredentialVault()
    v.store("amazon_email", "kushalpatel@gmail.com")
    m = v.masked("amazon_email")
    assert "kushalpatel" not in m   # partial
    assert "@gmail.com" in m        # domain visible
    assert "ku" in m                # first 2 chars shown


def test_masked_phone():
    v = CredentialVault()
    v.store("flipkart_phone", "9205359199")
    m = v.masked("flipkart_phone")
    assert "920" in m               # first 3 shown
    assert "199" in m               # last 3 shown
    assert "****" in m              # middle masked


def test_has():
    v = CredentialVault()
    assert not v.has("x")
    v.store("x", "val")
    assert v.has("x")


def test_empty_store_is_skipped():
    v = CredentialVault()
    v.store("x", "")   # empty string — should not be stored
    assert not v.has("x")
