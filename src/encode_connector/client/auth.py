"""Secure credential management for ENCODE API authentication.

Credentials are stored in the OS keyring (macOS Keychain, Linux Secret Service,
Windows Credential Locker). Falls back to a Fernet-encrypted file when no keyring
is available. That file's key is derived from the machine name, the user name and
a salt stored beside it, none of them secret: the file is readable only by its
owner and keeps the keys out of plain text, but it does not protect them from
someone who can read the owner's files. Credentials from
ENCODE_ACCESS_KEY/ENCODE_SECRET_KEY are kept in memory only and never stored.

Credentials never appear in logs, error messages, or are sent anywhere
except the ENCODE API over HTTPS.
"""

from __future__ import annotations

import base64
import hashlib
import logging
import os
import platform
from pathlib import Path

logger = logging.getLogger(__name__)


def read_env_credentials() -> tuple[str | None, str | None]:
    """ENCODE_ACCESS_KEY and ENCODE_SECRET_KEY, or (None, None) when they do not hold a key pair.

    The plugin passes its two credential options this way. An option left empty arrives as "",
    and a client that does not fill plugin options passes the "${...}" placeholder itself;
    neither is a key.
    """
    access_key = os.environ.get("ENCODE_ACCESS_KEY", "")
    secret_key = os.environ.get("ENCODE_SECRET_KEY", "")
    if not access_key or not secret_key or access_key.startswith("${") or secret_key.startswith("${"):
        return None, None
    return access_key, secret_key


def _get_machine_key(salt_path: Path | None = None) -> bytes:
    """Derive a machine-specific encryption key for fallback file storage.

    Uses PBKDF2 with a random salt stored alongside the credentials file.
    The salt is generated once and reused for subsequent key derivations.
    """
    if salt_path is None:
        salt_path = Path.home() / ".encode_connector" / ".salt"

    # Generate or read the salt
    if salt_path.exists():
        salt = salt_path.read_bytes()
    else:
        salt_path.parent.mkdir(parents=True, exist_ok=True)
        salt = os.urandom(32)
        salt_path.write_bytes(salt)
        salt_path.chmod(0o600)

    # Combine machine-specific values as key material
    import getpass

    try:
        login = getpass.getuser()
    except (KeyError, OSError):
        # getpass.getuser() raises KeyError in containers/CI where the user
        # is not in the password database, or OSError in restricted environments
        login = os.environ.get("USER", os.environ.get("USERNAME", "encode-user"))
    material = f"{platform.node()}-{login}-encode-connector"

    # Use PBKDF2 with 600,000 iterations (OWASP recommendation)
    dk = hashlib.pbkdf2_hmac("sha256", material.encode(), salt, 600_000, dklen=32)
    return base64.urlsafe_b64encode(dk)


class CredentialManager:
    """Manages ENCODE API credentials with secure storage.

    Lookup priority:
    1. Environment variables ENCODE_ACCESS_KEY/ENCODE_SECRET_KEY (read-only, never stored, so
       the configuration that sets them stays their only source)
    2. OS keyring (macOS Keychain, Linux Secret Service, Windows Credential Locker)
    3. Fernet-encrypted file at ~/.encode_connector/credentials.enc
    """

    SERVICE_NAME = "encode-connector"
    _fallback_dir = Path.home() / ".encode_connector"
    _fallback_file = _fallback_dir / "credentials.enc"

    def __init__(self) -> None:
        self._access_key: str | None = None
        self._secret_key: str | None = None
        self._keyring_available: bool | None = None
        # the last probe found a backend that is locked or could not be reached
        self._keyring_unreachable = False
        # set by clear_credentials: nothing may re-supply what the user just removed, not the env
        # vars and not a store that could not be emptied
        self._cleared = False

    def _check_keyring(self, *, again: bool = False) -> bool:
        """Check if OS keyring is available.

        The answer is cached, so the reads behind every request ask the keyring once. A backend
        that is there but locked or unreachable answers False like a missing one; ``again=True``
        (storing and clearing) asks such a backend once more rather than treating keys it may
        hold as absent.
        """
        if again and self._keyring_unreachable:
            self._keyring_available = None
        if self._keyring_available is not None:
            return self._keyring_available
        self._keyring_unreachable = False
        try:
            import keyring
            from keyring.errors import NoKeyringError

            try:
                # Test keyring access
                keyring.get_password(self.SERVICE_NAME, "__test__")
                self._keyring_available = True
            except NoKeyringError:
                self._keyring_available = False
            except Exception as e:
                logger.debug("Keyring could not be reached: %s", type(e).__name__)
                self._keyring_available = False
                self._keyring_unreachable = True
        except ImportError:
            self._keyring_available = False

        return self._keyring_available

    def _read_from_keyring(self) -> tuple[str | None, str | None]:
        """Read credentials from OS keyring."""
        if not self._check_keyring():
            return None, None
        try:
            import keyring

            access_key = keyring.get_password(self.SERVICE_NAME, "access_key")
            secret_key = keyring.get_password(self.SERVICE_NAME, "secret_key")
            return access_key, secret_key
        except Exception:
            return None, None

    def _write_to_keyring(self, access_key: str, secret_key: str) -> bool:
        """Store credentials in OS keyring. Returns True on success."""
        if not self._check_keyring(again=True):
            return False
        try:
            import keyring

            keyring.set_password(self.SERVICE_NAME, "access_key", access_key)
            keyring.set_password(self.SERVICE_NAME, "secret_key", secret_key)
            logger.info("Credentials stored in OS keyring")
            return True
        except Exception as e:
            logger.warning("Failed to store credentials in keyring: %s", type(e).__name__)
            return False

    def _read_from_encrypted_file(self) -> tuple[str | None, str | None]:
        """Read credentials from Fernet-encrypted file."""
        if not self._fallback_file.exists():
            return None, None
        try:
            from cryptography.fernet import Fernet

            key = _get_machine_key()
            f = Fernet(key)
            data = f.decrypt(self._fallback_file.read_bytes()).decode()
            parts = data.split("\n", 1)
            if len(parts) == 2:
                return parts[0], parts[1]
        except Exception:
            logger.warning("Failed to decrypt credential file")
        return None, None

    def _write_to_encrypted_file(self, access_key: str, secret_key: str) -> bool:
        """Store credentials in Fernet-encrypted file."""
        try:
            from cryptography.fernet import Fernet

            self._fallback_dir.mkdir(parents=True, exist_ok=True)
            # Restrict directory permissions
            self._fallback_dir.chmod(0o700)

            key = _get_machine_key()
            f = Fernet(key)
            data = f"{access_key}\n{secret_key}"
            encrypted = f.encrypt(data.encode())
            self._fallback_file.write_bytes(encrypted)
            # Restrict file permissions
            self._fallback_file.chmod(0o600)
            logger.info("Credentials stored in encrypted file")
            return True
        except Exception as e:
            logger.warning("Failed to write encrypted credential file: %s", type(e).__name__)
            return False

    def _read_from_env(self) -> tuple[str | None, str | None]:
        """Read credentials from environment variables (see read_env_credentials)."""
        return read_env_credentials()

    def get_credentials(self) -> tuple[str | None, str | None]:
        """Get ENCODE API credentials from the most secure available source.

        Checks in order: cache -> env vars -> keyring -> encrypted file.
        Env var credentials are cached in memory only, not written to the keyring or the file.

        Returns:
            Tuple of (access_key, secret_key), both None if no credentials found.
        """
        # Check cache first
        if self._access_key and self._secret_key:
            return self._access_key, self._secret_key

        # After a clear, nothing is read back until new credentials are stored
        if self._cleared:
            return None, None

        access_key, secret_key = self._read_from_env()
        if access_key and secret_key:
            self._access_key = access_key
            self._secret_key = secret_key
            return access_key, secret_key

        # Try keyring
        access_key, secret_key = self._read_from_keyring()
        if access_key and secret_key:
            self._access_key = access_key
            self._secret_key = secret_key
            return access_key, secret_key

        # Try encrypted file
        access_key, secret_key = self._read_from_encrypted_file()
        if access_key and secret_key:
            self._access_key = access_key
            self._secret_key = secret_key
            return access_key, secret_key

        return None, None

    def store_credentials(self, access_key: str, secret_key: str) -> str:
        """Store credentials in the most secure available storage.

        Returns:
            Description of where credentials were stored.
        """
        self._access_key = access_key
        self._secret_key = secret_key
        self._cleared = False

        if self._write_to_keyring(access_key, secret_key):
            return "OS keyring (macOS Keychain / Linux Secret Service / Windows Credential Locker)"

        if self._write_to_encrypted_file(access_key, secret_key):
            return f"Encrypted file ({self._fallback_file})"

        return "Memory only (credentials will not persist across sessions)"

    def clear_credentials(self) -> bool:
        """Remove all stored credentials.

        Nothing is read back in this process afterwards (not ENCODE_ACCESS_KEY/ENCODE_SECRET_KEY,
        the keyring or the file) until new credentials are stored, so a store that could not be
        emptied does not bring them back. A new process reads the environment again.

        Returns:
            True when no stored credential is left, False when the keyring or the file could
            not be emptied.
        """
        self._access_key = None
        self._secret_key = None
        self._cleared = True

        keyring_empty = self._clear_keyring()
        file_gone = self._clear_encrypted_file()
        return keyring_empty and file_gone

    def _clear_keyring(self) -> bool:
        """Delete both keyring entries. True when neither is left."""
        if not self._check_keyring(again=True):
            # True only when there is no keyring backend; one that could not be reached may
            # still hold the keys
            return not self._keyring_unreachable
        import keyring

        entries = ("access_key", "secret_key")
        for entry in entries:
            try:
                keyring.delete_password(self.SERVICE_NAME, entry)
            except Exception as e:
                # a missing entry raises too; what counts is what is left, checked below
                logger.debug("Keyring delete of %s: %s", entry, type(e).__name__)
        try:
            return not any(keyring.get_password(self.SERVICE_NAME, entry) for entry in entries)
        except Exception as e:
            logger.warning("Could not confirm the keyring is empty: %s", type(e).__name__)
            return False

    def _clear_encrypted_file(self) -> bool:
        """Delete the credential file. True when it is gone."""
        try:
            self._fallback_file.unlink(missing_ok=True)
        except OSError as e:
            logger.warning("Failed to delete the credential file: %s", type(e).__name__)
            return False
        return True

    @property
    def has_credentials(self) -> bool:
        """Check if credentials are available without revealing them."""
        access_key, secret_key = self.get_credentials()
        return bool(access_key and secret_key)

    def get_auth_header(self) -> dict[str, str] | None:
        """Get HTTP Basic auth header for ENCODE API.

        Returns:
            Dict with Authorization header, or None if no credentials.
        """
        access_key, secret_key = self.get_credentials()
        if not access_key or not secret_key:
            return None

        token = base64.b64encode(f"{access_key}:{secret_key}".encode()).decode()
        return {"Authorization": f"Basic {token}"}
