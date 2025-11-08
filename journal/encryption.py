"""
Encryption utilities for secure journal storage
"""

import os
import base64
from pathlib import Path
from typing import Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class EncryptionManager:
    """Manages encryption and decryption of journal entries"""

    def __init__(self, key_path: str = None, password: str = None):
        """Initialize encryption manager

        Args:
            key_path: Path to encryption key file
            password: Password for key derivation (if no key file exists)
        """
        if key_path is None:
            key_path = os.path.expanduser("~/.journal_key")

        self.key_path = key_path
        self.cipher = self._load_or_create_cipher(password)

    def _load_or_create_cipher(self, password: str = None) -> Fernet:
        """Load existing key or create a new one

        Args:
            password: Password for key derivation

        Returns:
            Fernet cipher instance
        """
        if os.path.exists(self.key_path):
            # Load existing key
            with open(self.key_path, 'rb') as f:
                key = f.read()
        else:
            # Create new key
            if password:
                # Derive key from password
                key = self._derive_key_from_password(password)
            else:
                # Generate random key
                key = Fernet.generate_key()

            # Save key securely
            self._save_key(key)

        return Fernet(key)

    def _derive_key_from_password(self, password: str, salt: bytes = None) -> bytes:
        """Derive encryption key from password using PBKDF2

        Args:
            password: User password
            salt: Optional salt (generated if not provided)

        Returns:
            Derived key
        """
        if salt is None:
            salt = os.urandom(16)

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )

        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))

        # Store salt with key
        return salt + key

    def _save_key(self, key: bytes):
        """Save encryption key to file with restricted permissions

        Args:
            key: Encryption key to save
        """
        # Create key file with restricted permissions (user read/write only)
        fd = os.open(self.key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)

        with os.fdopen(fd, 'wb') as f:
            f.write(key)

    def encrypt(self, plaintext: str) -> bytes:
        """Encrypt text

        Args:
            plaintext: Text to encrypt

        Returns:
            Encrypted bytes
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')

        return self.cipher.encrypt(plaintext)

    def decrypt(self, ciphertext: bytes) -> str:
        """Decrypt text

        Args:
            ciphertext: Encrypted bytes

        Returns:
            Decrypted text
        """
        plaintext = self.cipher.decrypt(ciphertext)
        return plaintext.decode('utf-8')

    @staticmethod
    def generate_key_file(output_path: str, password: str = None) -> str:
        """Generate a new encryption key file

        Args:
            output_path: Where to save the key
            password: Optional password for key derivation

        Returns:
            Path to created key file
        """
        manager = EncryptionManager(key_path=output_path, password=password)
        return output_path

    def change_password(self, old_password: str, new_password: str):
        """Change encryption password (re-encrypt all entries)

        Args:
            old_password: Current password
            new_password: New password

        Note:
            This method requires re-encrypting all journal entries
        """
        # This is a placeholder - full implementation would need to:
        # 1. Decrypt all entries with old key
        # 2. Generate new key from new password
        # 3. Re-encrypt all entries with new key
        raise NotImplementedError("Password change requires re-encryption of all entries")
