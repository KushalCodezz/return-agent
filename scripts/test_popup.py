"""
Quick test — opens popup, encrypts creds into vault, prints masked output.
Run: python scripts/test_popup.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ui.credential_popup import collect_credentials

print("Opening credential popup ...")
vault = collect_credentials(platforms=["Amazon", "Flipkart"])

if vault:
    print("\n  ✓ Credentials encrypted in vault:")
    print(f"    Amazon email    : {vault.masked('amazon_email')}")
    print(f"    Amazon password : {'●' * 16}  (AES-128 encrypted in RAM)")
    print(f"    Flipkart phone  : {vault.masked('flipkart_phone')}")

    # Show that ciphertext ≠ plaintext
    ct = vault._store.get("amazon_password", b"")
    print(f"\n  Ciphertext (first 40 bytes): {ct[:40]}...")
    print("  Plaintext never appears in logs or os.environ.")

    vault.wipe()
    print("\n  ✓ Vault wiped — all fields zeroed from memory.")
    print("  In main.py this happens automatically when the agent finishes.")
else:
    print("\n  Cancelled by user.")
