import base64  # convert binary data to text format
import os
import getpass  # hide password input
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet, InvalidToken


def generate_key(master_password: str, salt: bytes) -> bytes:
    if not master_password:
        raise ValueError("Master password cannot be empty")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
    )

    key = kdf.derive(master_password.encode())
    return base64.urlsafe_b64encode(key)


def encrypt_data(data: str, master_password: str) -> dict:
    if not data:
        raise ValueError("Data cannot be empty")

    salt = os.urandom(16)
    key = generate_key(master_password, salt)

    f = Fernet(key)
    encrypted = f.encrypt(data.encode())

    return {
        "salt": base64.urlsafe_b64encode(salt).decode(),
        "ciphertext": encrypted.decode()
    }


def decrypt_data(encrypted_dict: dict, master_password: str) -> str:
    try:
        salt = base64.urlsafe_b64decode(encrypted_dict["salt"])
        key = generate_key(master_password, salt)

        f = Fernet(key)
        decrypted = f.decrypt(encrypted_dict["ciphertext"].encode())

        return decrypted.decode()

    except (InvalidToken, KeyError):
        raise ValueError("Incorrect password or corrupted data")


# ================= MAIN PROGRAM =================

if __name__ == "__main__":
    try:
        # Hidden password input
        master = getpass.getpass("Enter master password: ")

        # Example message
        original = "this is a secret message"

        encrypted = encrypt_data(original, master)
        print("\nEncrypted:", encrypted)

        decrypted = decrypt_data(encrypted, master)
        print("Decrypted:", decrypted)

    except ValueError as e:
        print("❌ Error:", e)

    except Exception as e:
        print("⚠️ Unexpected error:", e)