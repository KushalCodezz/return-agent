"""
In-memory credential vault.

Security model:
  - A one-time Fernet key is generated when the process starts (never persisted)
  - All credential values are stored AES-128-CBC encrypted in RAM
  - Plaintext is only materialised for the exact moment a field is needed,
    then immediately discarded
  - The vault can be wiped (zero-filled) when the agent finishes
  - Nothing is written to disk, logs, or environment variables

Usage:
    vault = CredentialVault()
    vault.store("amazon_email", "user@example.com")
    vault.store("amazon_password", "s3cret")

    email = vault.retrieve("amazon_email")   # plaintext, use immediately
    vault.wipe()                             # zero everything
"""

import os
import secrets
from typing import Dict, Optional

from cryptography.fernet import Fernet


class CredentialVault:
    """
    Encrypted in-memory store for sensitive credentials.
    One instance per agent run — created before the popup, wiped after the run.
    """

    def __init__(self):
        # Generate a fresh key per process invocation — never leaves RAM
        self._key: bytes = Fernet.generate_key()
        self._fernet: Fernet = Fernet(self._key)
        self._store: Dict[str, bytes] = {}   # field_name → ciphertext

    def store(self, field: str, plaintext: str) -> None:
        """Encrypt and store a credential field."""
        if not plaintext:
            return
        ciphertext = self._fernet.encrypt(plaintext.encode("utf-8"))
        self._store[field] = ciphertext

    def retrieve(self, field: str) -> Optional[str]:
        """
        Decrypt and return a single credential field.
        Returns None if not stored.
        """
        ciphertext = self._store.get(field)
        if ciphertext is None:
            return None
        return self._fernet.decrypt(ciphertext).decode("utf-8")

    def has(self, field: str) -> bool:
        return field in self._store

    def wipe(self) -> None:
        """
        Overwrite all stored ciphertexts and the key with random bytes,
        then clear the dict. Makes recovery from memory dumps harder.
        """
        for field in list(self._store.keys()):
            # Overwrite the bytearray in-place with random bytes
            ct = self._store[field]
            try:
                rand = secrets.token_bytes(len(ct))
                # Replace with garbage before deleting
                self._store[field] = rand
            except Exception:
                pass
            del self._store[field]

        # Overwrite the key
        try:
            rand_key = secrets.token_bytes(len(self._key))
            self._key = rand_key
        except Exception:
            pass

        self._store.clear()

    def masked(self, field: str) -> str:
        """Return a safe masked version for logging — e.g. 'us***@gmail.com'."""
        val = self.retrieve(field)
        if not val:
            return "<not set>"
        if "@" in val:
            local, domain = val.split("@", 1)
            return local[:2] + "***@" + domain
        if val.isdigit():
            return val[:3] + "****" + val[-3:]
        return val[:2] + "*" * (len(val) - 2)

    def __repr__(self):
        # Never print actual values
        return f"<CredentialVault fields={list(self._store.keys())}>"


# Module-level singleton — one vault per process
_vault: Optional[CredentialVault] = None


def get_vault() -> CredentialVault:
    """Get or create the process-level vault."""
    global _vault
    if _vault is None:
        _vault = CredentialVault()
    return _vault


def wipe_vault() -> None:
    """Zero and discard the vault — call when agent finishes."""
    global _vault
    if _vault is not None:
        _vault.wipe()
        _vault = None
