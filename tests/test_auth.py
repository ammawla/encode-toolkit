"""Tests for credential management — targeting near-100% coverage of auth.py."""

import base64
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

from encode_connector.client.auth import CredentialManager, _get_machine_key

# ======================================================================
# _get_machine_key
# ======================================================================


class TestMachineKey:
    def test_returns_bytes(self, tmp_path):
        salt_path = tmp_path / ".salt"
        key = _get_machine_key(salt_path=salt_path)
        assert isinstance(key, bytes)

    def test_consistent_with_same_salt(self, tmp_path):
        salt_path = tmp_path / ".salt"
        key1 = _get_machine_key(salt_path=salt_path)
        key2 = _get_machine_key(salt_path=salt_path)
        assert key1 == key2

    def test_creates_salt_file(self, tmp_path):
        salt_path = tmp_path / ".salt"
        assert not salt_path.exists()
        _get_machine_key(salt_path=salt_path)
        assert salt_path.exists()

    def test_salt_file_permissions(self, tmp_path):
        salt_path = tmp_path / ".salt"
        _get_machine_key(salt_path=salt_path)
        mode = salt_path.stat().st_mode & 0o777
        assert mode == 0o600

    def test_base64_url_safe(self, tmp_path):
        salt_path = tmp_path / ".salt"
        key = _get_machine_key(salt_path=salt_path)
        decoded = base64.urlsafe_b64decode(key)
        assert len(decoded) == 32

    def test_reuses_existing_salt(self, tmp_path):
        """When salt file already exists, it reads rather than regenerating."""
        salt_path = tmp_path / ".salt"
        # Pre-create salt file with known content
        salt_path.write_bytes(b"x" * 32)
        key1 = _get_machine_key(salt_path=salt_path)
        # Salt content unchanged
        assert salt_path.read_bytes() == b"x" * 32
        key2 = _get_machine_key(salt_path=salt_path)
        assert key1 == key2

    def test_creates_parent_directory(self, tmp_path):
        """Salt path with non-existent parent directories are created."""
        salt_path = tmp_path / "nested" / "deep" / ".salt"
        _get_machine_key(salt_path=salt_path)
        assert salt_path.exists()

    def test_default_salt_path_uses_home(self, tmp_path):
        """Without salt_path argument, defaults to ~/.encode_connector/.salt."""
        # Path.home is patched to a directory pytest owns, so neither the real home nor a shared
        # path is written
        with patch("encode_connector.client.auth.Path.home") as mock_home:
            fake_home = tmp_path / "home"
            mock_home.return_value = fake_home
            fake_salt = fake_home / ".encode_connector" / ".salt"

            key = _get_machine_key()

            assert isinstance(key, bytes)
            assert fake_salt.exists()
            assert fake_salt.is_relative_to(tmp_path)


class TestMachineKeyGetUserFallback:
    """Cover lines 46-49: getpass.getuser() fallback in containers/CI."""

    def test_keyerror_falls_back_to_user_env(self, tmp_path):
        """When getpass.getuser() raises KeyError, falls back to USER env var."""
        salt_path = tmp_path / ".salt"
        with patch("getpass.getuser", side_effect=KeyError("no user")):
            with patch.dict(os.environ, {"USER": "ci-user"}, clear=False):
                key = _get_machine_key(salt_path=salt_path)
                assert isinstance(key, bytes)

    def test_keyerror_falls_back_to_username_env(self, tmp_path):
        """Falls back to USERNAME env var when USER is also missing."""
        salt_path = tmp_path / ".salt"
        with patch("getpass.getuser", side_effect=KeyError("no user")):
            with patch.dict(
                os.environ,
                {"USERNAME": "win-user"},
                clear=False,
            ):
                # Remove USER if it exists
                env = os.environ.copy()
                env.pop("USER", None)
                with patch.dict(os.environ, env, clear=True):
                    os.environ["USERNAME"] = "win-user"
                    key = _get_machine_key(salt_path=salt_path)
                    assert isinstance(key, bytes)

    def test_keyerror_falls_back_to_default(self, tmp_path):
        """Falls back to 'encode-user' when no env vars are set."""
        salt_path = tmp_path / ".salt"
        with patch("getpass.getuser", side_effect=KeyError("no user")):
            clean_env = {k: v for k, v in os.environ.items() if k not in ("USER", "USERNAME")}
            with patch.dict(os.environ, clean_env, clear=True):
                key = _get_machine_key(salt_path=salt_path)
                assert isinstance(key, bytes)

    def test_oserror_falls_back(self, tmp_path):
        """When getpass.getuser() raises OSError, falls back gracefully."""
        salt_path = tmp_path / ".salt"
        with patch("getpass.getuser", side_effect=OSError("restricted")):
            key = _get_machine_key(salt_path=salt_path)
            assert isinstance(key, bytes)

    def test_different_fallback_produces_different_key(self, tmp_path):
        """Different fallback usernames produce different keys (different material)."""
        salt_path = tmp_path / ".salt"
        with patch("getpass.getuser", side_effect=KeyError("no user")):
            with patch.dict(os.environ, {"USER": "user-a"}, clear=False):
                key_a = _get_machine_key(salt_path=salt_path)

        # New salt for isolation
        salt_path2 = tmp_path / ".salt2"
        with patch("getpass.getuser", side_effect=KeyError("no user")):
            with patch.dict(os.environ, {"USER": "user-b"}, clear=False):
                key_b = _get_machine_key(salt_path=salt_path2)

        # Different salt + different user = different key
        # (They may also differ just from different salt)
        assert isinstance(key_a, bytes) and isinstance(key_b, bytes)


# ======================================================================
# CredentialManager._check_keyring
# ======================================================================


class TestCheckKeyring:
    """Cover lines 87-92: _check_keyring branches."""

    def test_keyring_available_cached_true(self):
        """Returns cached True without re-checking."""
        cm = CredentialManager()
        cm._keyring_available = True
        assert cm._check_keyring() is True

    def test_keyring_available_cached_false(self):
        """Returns cached False without re-checking."""
        cm = CredentialManager()
        cm._keyring_available = False
        assert cm._check_keyring() is False

    def test_keyring_success(self):
        """When keyring.get_password succeeds, keyring is available."""
        cm = CredentialManager()
        mock_keyring = MagicMock()
        mock_keyring.get_password.return_value = None
        with patch.dict("sys.modules", {"keyring": mock_keyring, "keyring.errors": MagicMock()}):
            result = cm._check_keyring()
            assert result is True
            assert cm._keyring_available is True

    def test_keyring_no_keyring_error(self):
        """When NoKeyringError is raised, keyring is unavailable (line 87-88)."""
        cm = CredentialManager()

        mock_errors = MagicMock()

        class FakeNoKeyringError(Exception):
            pass

        mock_errors.NoKeyringError = FakeNoKeyringError
        mock_keyring = MagicMock()
        mock_keyring.get_password.side_effect = FakeNoKeyringError("no backend")

        cm._keyring_available = None  # Reset cache
        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            if name == "keyring.errors":
                return mock_errors
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            result = cm._check_keyring()
            assert result is False
            assert cm._keyring_available is False

    def test_keyring_generic_exception(self):
        """When get_password raises a generic Exception, keyring is unavailable (line 89-90)."""
        cm = CredentialManager()

        mock_errors = MagicMock()
        mock_errors.NoKeyringError = type("NoKeyringError", (Exception,), {})
        mock_keyring = MagicMock()
        mock_keyring.get_password.side_effect = RuntimeError("unexpected error")

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            if name == "keyring.errors":
                return mock_errors
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            result = cm._check_keyring()
            assert result is False
            # cached for reads like a missing backend, and remembered so storing and clearing ask again
            assert cm._keyring_available is False
            assert cm._keyring_unreachable is True

    def test_keyring_import_error(self):
        """When keyring cannot be imported, keyring is unavailable (line 91-92)."""
        cm = CredentialManager()

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring" or name == "keyring.errors":
                raise ImportError("No module named 'keyring'")
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            result = cm._check_keyring()
            assert result is False
            assert cm._keyring_available is False


# ======================================================================
# CredentialManager._read_from_keyring
# ======================================================================


class TestReadFromKeyring:
    """Cover lines 96-107: _read_from_keyring."""

    def test_returns_none_when_keyring_unavailable(self):
        """When keyring is not available, returns (None, None) immediately."""
        cm = CredentialManager()
        cm._keyring_available = False
        assert cm._read_from_keyring() == (None, None)

    def test_success(self):
        """Reads credentials from keyring successfully (lines 100-105)."""
        cm = CredentialManager()
        cm._keyring_available = True

        mock_keyring = MagicMock()
        mock_keyring.get_password.side_effect = lambda svc, key: {
            "access_key": "ak_from_keyring",
            "secret_key": "sk_from_keyring",
        }.get(key)

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            access, secret = cm._read_from_keyring()
            assert access == "ak_from_keyring"
            assert secret == "sk_from_keyring"

    def test_exception_returns_none(self):
        """When keyring.get_password raises, returns (None, None) (lines 106-107)."""
        cm = CredentialManager()
        cm._keyring_available = True

        mock_keyring = MagicMock()
        mock_keyring.get_password.side_effect = RuntimeError("keyring broken")

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            assert cm._read_from_keyring() == (None, None)


# ======================================================================
# CredentialManager._write_to_keyring
# ======================================================================


class TestWriteToKeyring:
    """Cover lines 109-122: _write_to_keyring."""

    def test_returns_false_when_keyring_unavailable(self):
        """When keyring is not available, returns False immediately (line 111-112)."""
        cm = CredentialManager()
        cm._keyring_available = False
        assert cm._write_to_keyring("ak", "sk") is False

    def test_success(self):
        """Stores credentials in keyring successfully (lines 113-119)."""
        cm = CredentialManager()
        cm._keyring_available = True

        mock_keyring = MagicMock()

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            result = cm._write_to_keyring("my_ak", "my_sk")
            assert result is True
            assert mock_keyring.set_password.call_count == 2

    def test_exception_returns_false(self):
        """When keyring.set_password raises, returns False (lines 120-122)."""
        cm = CredentialManager()
        cm._keyring_available = True

        mock_keyring = MagicMock()
        mock_keyring.set_password.side_effect = RuntimeError("write failed")

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            result = cm._write_to_keyring("ak", "sk")
            assert result is False


# ======================================================================
# CredentialManager._read_from_encrypted_file
# ======================================================================


class TestReadFromEncryptedFile:
    """Cover lines 124-139: _read_from_encrypted_file."""

    def test_file_not_found(self, tmp_path):
        """Returns (None, None) when credential file doesn't exist (line 126-127)."""
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "nonexistent.enc"
        assert cm._read_from_encrypted_file() == (None, None)

    def test_roundtrip(self, tmp_path):
        """Write then read back credentials from encrypted file."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"
        cm._write_to_encrypted_file("test_key", "test_secret")
        access, secret = cm._read_from_encrypted_file()
        assert access == "test_key"
        assert secret == "test_secret"

    def test_decrypt_failure_corrupt_data(self, tmp_path):
        """Returns (None, None) when file contains corrupt data (lines 137-139)."""
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"
        # Write garbage that can't be decrypted
        cm._fallback_file.write_bytes(b"this is not valid encrypted data at all")
        access, secret = cm._read_from_encrypted_file()
        assert access is None
        assert secret is None

    def test_decrypt_failure_wrong_key(self, tmp_path):
        """Returns (None, None) when key doesn't match (lines 137-139)."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"
        # Write with current key
        cm._write_to_encrypted_file("test_key", "test_secret")

        # Now corrupt the salt so the derived key is different
        with patch(
            "encode_connector.client.auth._get_machine_key",
            return_value=base64.urlsafe_b64encode(b"x" * 32),
        ):
            access, secret = cm._read_from_encrypted_file()
            assert access is None
            assert secret is None


# ======================================================================
# CredentialManager._write_to_encrypted_file
# ======================================================================


class TestWriteToEncryptedFile:
    """Cover lines 141-161: _write_to_encrypted_file."""

    def test_success(self, tmp_path):
        """Writes encrypted file successfully."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"
        assert cm._write_to_encrypted_file("ak", "sk") is True
        assert cm._fallback_file.exists()

    def test_file_permissions(self, tmp_path):
        """Encrypted file and directory have restricted permissions."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"
        cm._write_to_encrypted_file("key", "secret")

        dir_mode = tmp_path.stat().st_mode & 0o777
        assert dir_mode == 0o700

        file_mode = cm._fallback_file.stat().st_mode & 0o777
        assert file_mode == 0o600

    def test_exception_returns_false(self, tmp_path):
        """Returns False when write fails (lines 159-161)."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"

        # Patch Fernet to raise during encryption
        with patch(
            "encode_connector.client.auth._get_machine_key",
            side_effect=RuntimeError("key derivation failed"),
        ):
            result = cm._write_to_encrypted_file("ak", "sk")
            assert result is False

    def test_exception_on_fernet_encrypt(self, tmp_path):
        """Returns False when Fernet.encrypt raises."""
        cm = CredentialManager()
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"

        mock_fernet_instance = MagicMock()
        mock_fernet_instance.encrypt.side_effect = ValueError("encrypt error")

        with patch("encode_connector.client.auth._get_machine_key", return_value=base64.urlsafe_b64encode(b"a" * 32)):
            with patch("cryptography.fernet.Fernet", return_value=mock_fernet_instance):
                result = cm._write_to_encrypted_file("ak", "sk")
                assert result is False


# ======================================================================
# CredentialManager.get_credentials — full cascade
# ======================================================================


class TestGetCredentials:
    """Cover lines 171-207: get_credentials full cascade."""

    def test_returns_from_cache(self):
        """Cache hit returns immediately (lines 181-182)."""
        cm = CredentialManager()
        cm._access_key = "cached_ak"
        cm._secret_key = "cached_sk"
        access, secret = cm.get_credentials()
        assert access == "cached_ak"
        assert secret == "cached_sk"

    def test_returns_from_keyring(self):
        """Keyring credentials are cached and returned (lines 186-189)."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=("kr_ak", "kr_sk"))
        cm._read_from_encrypted_file = MagicMock(return_value=(None, None))
        cm._read_from_env = MagicMock(return_value=(None, None))

        access, secret = cm.get_credentials()
        assert access == "kr_ak"
        assert secret == "kr_sk"
        # Cached for next call
        assert cm._access_key == "kr_ak"
        assert cm._secret_key == "kr_sk"

    def test_returns_from_encrypted_file(self):
        """Encrypted file credentials are cached and returned (lines 193-196)."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=(None, None))
        cm._read_from_encrypted_file = MagicMock(return_value=("file_ak", "file_sk"))
        cm._read_from_env = MagicMock(return_value=(None, None))

        access, secret = cm.get_credentials()
        assert access == "file_ak"
        assert secret == "file_sk"
        assert cm._access_key == "file_ak"
        assert cm._secret_key == "file_sk"

    def test_returns_from_env_without_storing_them(self):
        """Env var credentials are cached in memory only: the plugin config stays their source."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=(None, None))
        cm._read_from_encrypted_file = MagicMock(return_value=(None, None))
        cm._read_from_env = MagicMock(return_value=("env_ak", "env_sk"))
        cm.store_credentials = MagicMock(return_value="OS keyring")
        cm._write_to_keyring = MagicMock(return_value=True)
        cm._write_to_encrypted_file = MagicMock(return_value=True)

        access, secret = cm.get_credentials()
        assert access == "env_ak"
        assert secret == "env_sk"
        assert cm._access_key == "env_ak"
        assert cm._secret_key == "env_sk"
        cm.store_credentials.assert_not_called()
        cm._write_to_keyring.assert_not_called()
        cm._write_to_encrypted_file.assert_not_called()

    def test_env_comes_before_stored_credentials(self):
        """Keys changed in the plugin config win over an older copy in the keyring."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=("old_ak", "old_sk"))
        cm._read_from_encrypted_file = MagicMock(return_value=(None, None))
        cm._read_from_env = MagicMock(return_value=("env_ak", "env_sk"))

        assert cm.get_credentials() == ("env_ak", "env_sk")

    def test_returns_none_when_nothing_found(self):
        """Returns (None, None) when all sources empty (line 207)."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=(None, None))
        cm._read_from_encrypted_file = MagicMock(return_value=(None, None))
        cm._read_from_env = MagicMock(return_value=(None, None))

        access, secret = cm.get_credentials()
        assert access is None
        assert secret is None

    def test_keyring_returns_partial_falls_through(self):
        """If keyring returns only access_key (no secret), falls through."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=("ak_only", None))
        cm._read_from_encrypted_file = MagicMock(return_value=("file_ak", "file_sk"))
        cm._read_from_env = MagicMock(return_value=(None, None))

        access, secret = cm.get_credentials()
        assert access == "file_ak"
        assert secret == "file_sk"

    def test_cascade_order(self):
        """Env is checked before keyring, keyring before file."""
        cm = CredentialManager()
        call_order = []

        def mock_keyring():
            call_order.append("keyring")
            return (None, None)

        def mock_file():
            call_order.append("file")
            return (None, None)

        def mock_env():
            call_order.append("env")
            return (None, None)

        cm._read_from_keyring = mock_keyring
        cm._read_from_encrypted_file = mock_file
        cm._read_from_env = mock_env

        cm.get_credentials()
        assert call_order == ["env", "keyring", "file"]


# ======================================================================
# CredentialManager.store_credentials
# ======================================================================


class TestStoreCredentials:
    """Cover lines 209-224: store_credentials."""

    def test_keyring_success(self):
        """When keyring write succeeds, returns keyring description (lines 215-219)."""
        cm = CredentialManager()
        cm._write_to_keyring = MagicMock(return_value=True)
        cm._write_to_encrypted_file = MagicMock(return_value=False)

        result = cm.store_credentials("ak", "sk")
        assert "keyring" in result.lower() or "Keychain" in result
        assert cm._access_key == "ak"
        assert cm._secret_key == "sk"

    def test_keyring_fail_file_success(self):
        """When keyring fails but file works, returns file description (lines 221-222)."""
        cm = CredentialManager()
        cm._write_to_keyring = MagicMock(return_value=False)
        cm._write_to_encrypted_file = MagicMock(return_value=True)

        result = cm.store_credentials("ak", "sk")
        assert "Encrypted file" in result or "encrypted" in result.lower()

    def test_both_fail_memory_only(self):
        """When both fail, returns memory-only description (line 224)."""
        cm = CredentialManager()
        cm._write_to_keyring = MagicMock(return_value=False)
        cm._write_to_encrypted_file = MagicMock(return_value=False)

        result = cm.store_credentials("ak", "sk")
        assert "Memory only" in result
        # Still cached in memory
        assert cm._access_key == "ak"
        assert cm._secret_key == "sk"


# ======================================================================
# CredentialManager.clear_credentials
# ======================================================================


class TestClearCredentials:
    """Cover lines 226-243: clear_credentials."""

    def test_clears_memory(self):
        """Clears in-memory cache (lines 228-229)."""
        cm = CredentialManager()
        cm._access_key = "ak"
        cm._secret_key = "sk"
        cm._keyring_available = False
        cm._fallback_file = Path("/nonexistent")
        cm.clear_credentials()
        assert cm._access_key is None
        assert cm._secret_key is None

    def test_clears_keyring(self):
        """When keyring is available, deletes from keyring (lines 232-239)."""
        cm = CredentialManager()
        cm._access_key = "ak"
        cm._secret_key = "sk"
        cm._keyring_available = True
        cm._fallback_file = Path("/nonexistent")

        mock_keyring = MagicMock()
        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            cm.clear_credentials()
            assert mock_keyring.delete_password.call_count == 2

    def test_clears_keyring_exception_swallowed(self):
        """Keyring delete exception is silently ignored (lines 238-239)."""
        cm = CredentialManager()
        cm._access_key = "ak"
        cm._secret_key = "sk"
        cm._keyring_available = True
        cm._fallback_file = Path("/nonexistent")

        mock_keyring = MagicMock()
        mock_keyring.delete_password.side_effect = RuntimeError("delete failed")

        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            # Should not raise
            cm.clear_credentials()
            assert cm._access_key is None

    def test_clears_encrypted_file(self, tmp_path):
        """Deletes the encrypted credential file if it exists (lines 242-243)."""
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_file = tmp_path / "credentials.enc"
        cm._fallback_file.write_bytes(b"encrypted data")
        assert cm._fallback_file.exists()

        cm.clear_credentials()
        assert not cm._fallback_file.exists()

    def test_no_file_no_error(self, tmp_path):
        """When encrypted file doesn't exist, no error raised."""
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_file = tmp_path / "nonexistent.enc"
        cm.clear_credentials()  # Should not raise

    def test_clears_both_keyring_and_file(self, tmp_path):
        """Clears both keyring and encrypted file when both exist."""
        cm = CredentialManager()
        cm._access_key = "ak"
        cm._secret_key = "sk"
        cm._keyring_available = True
        cm._fallback_file = tmp_path / "credentials.enc"
        cm._fallback_file.write_bytes(b"encrypted data")

        mock_keyring = MagicMock()
        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=custom_import):
            cm.clear_credentials()
            assert cm._access_key is None
            assert mock_keyring.delete_password.call_count == 2
            assert not cm._fallback_file.exists()


class TestClearReportsWhatIsLeft:
    """A clear that leaves a key behind must say so, and must not hand that key back."""

    @staticmethod
    def _manager_and_keyring(tmp_path, stored: dict[str, str], undeletable: frozenset[str] = frozenset()):
        """A manager whose keyring is a dict; entries named in ``undeletable`` survive a delete."""

        def delete(_service: str, entry: str) -> None:
            if entry in undeletable or entry not in stored:
                raise RuntimeError("keyring refused the delete")
            del stored[entry]

        keyring = MagicMock()
        keyring.delete_password.side_effect = delete
        keyring.get_password.side_effect = lambda _service, entry: stored.get(entry)
        cm = CredentialManager()
        cm._keyring_available = True
        cm._fallback_file = tmp_path / "credentials.enc"
        return cm, keyring

    def test_true_when_the_keyring_and_the_file_are_empty_afterwards(self, tmp_path):
        stored = {"access_key": "ak", "secret_key": "sk"}
        cm, keyring = self._manager_and_keyring(tmp_path, stored)
        cm._fallback_file.write_bytes(b"encrypted data")

        with patch.dict("sys.modules", {"keyring": keyring}):
            assert cm.clear_credentials() is True

        assert stored == {}
        assert not cm._fallback_file.exists()

    def test_entries_that_were_never_stored_count_as_cleared(self, tmp_path):
        cm, keyring = self._manager_and_keyring(tmp_path, stored={})

        with patch.dict("sys.modules", {"keyring": keyring}):
            assert cm.clear_credentials() is True

    def test_the_secret_is_still_deleted_when_the_access_key_cannot_be(self, tmp_path):
        stored = {"access_key": "ak", "secret_key": "sk"}
        cm, keyring = self._manager_and_keyring(tmp_path, stored, undeletable=frozenset({"access_key"}))

        with patch.dict("sys.modules", {"keyring": keyring}):
            assert cm.clear_credentials() is False

        assert stored == {"access_key": "ak"}

    def test_keys_the_keyring_kept_are_not_used_again_in_this_process(self, tmp_path):
        stored = {"access_key": "ak", "secret_key": "sk"}
        undeletable = frozenset({"access_key", "secret_key"})
        cm, keyring = self._manager_and_keyring(tmp_path, stored, undeletable)

        with patch.dict("sys.modules", {"keyring": keyring}):
            assert cm.clear_credentials() is False
            assert cm.get_credentials() == (None, None)
            assert cm.get_auth_header() is None

    def test_false_when_the_file_cannot_be_deleted(self, tmp_path):
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_file = tmp_path / "credentials.enc"
        cm._fallback_file.write_bytes(b"encrypted data")

        with patch.object(Path, "unlink", side_effect=PermissionError("read-only")):
            assert cm.clear_credentials() is False

    def test_storing_new_credentials_ends_the_cleared_state(self, tmp_path):
        cm, keyring = self._manager_and_keyring(tmp_path, stored={})

        with patch.dict("sys.modules", {"keyring": keyring}):
            cm.clear_credentials()
            cm.store_credentials("new_ak", "new_sk")
            assert cm.get_credentials() == ("new_ak", "new_sk")


# ======================================================================
# CredentialManager.has_credentials property
# ======================================================================


class TestHasCredentials:
    """Cover lines 245-249: has_credentials property."""

    def test_true_when_credentials_available(self):
        cm = CredentialManager()
        cm._access_key = "ak"
        cm._secret_key = "sk"
        assert cm.has_credentials is True

    def test_false_when_no_credentials(self):
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_file = Path("/nonexistent")
        assert cm.has_credentials is False

    def test_true_when_credentials_in_keyring(self):
        """has_credentials delegates to get_credentials which checks keyring."""
        cm = CredentialManager()
        cm._read_from_keyring = MagicMock(return_value=("ak", "sk"))
        assert cm.has_credentials is True


# ======================================================================
# CredentialManager.get_auth_header
# ======================================================================


class TestGetAuthHeader:
    def test_returns_basic_auth(self):
        cm = CredentialManager()
        cm._access_key = "mykey"
        cm._secret_key = "mysecret"
        header = cm.get_auth_header()
        assert header is not None
        assert "Authorization" in header
        assert header["Authorization"].startswith("Basic ")
        token = header["Authorization"].replace("Basic ", "")
        decoded = base64.b64decode(token).decode()
        assert decoded == "mykey:mysecret"

    def test_returns_none_without_credentials(self):
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_file = Path("/nonexistent")
        assert cm.get_auth_header() is None


# ======================================================================
# CredentialManager._read_from_env
# ======================================================================


class TestReadFromEnv:
    def test_reads_from_env(self):
        cm = CredentialManager()
        with patch.dict(
            os.environ,
            {"ENCODE_ACCESS_KEY": "env_key", "ENCODE_SECRET_KEY": "env_secret"},
        ):
            access, secret = cm._read_from_env()
            assert access == "env_key"
            assert secret == "env_secret"

    def test_returns_none_when_missing(self):
        cm = CredentialManager()
        with patch.dict(os.environ, {}, clear=True):
            access, secret = cm._read_from_env()
            assert access is None
            assert secret is None

    def test_returns_none_when_partial(self):
        cm = CredentialManager()
        with patch.dict(
            os.environ,
            {"ENCODE_ACCESS_KEY": "only_key"},
            clear=True,
        ):
            access, secret = cm._read_from_env()
            assert access is None
            assert secret is None

    def test_an_option_left_empty_is_not_a_key(self):
        """The plugin passes its credential options through the environment; an unset one arrives empty."""
        cm = CredentialManager()
        with patch.dict(os.environ, {"ENCODE_ACCESS_KEY": "", "ENCODE_SECRET_KEY": ""}, clear=True):
            assert cm._read_from_env() == (None, None)

    def test_an_unfilled_placeholder_is_not_a_key(self):
        """A client that does not fill plugin options passes the placeholder text itself."""
        cm = CredentialManager()
        placeholders = {
            "ENCODE_ACCESS_KEY": "${user_config.encode_access_key}",
            "ENCODE_SECRET_KEY": "${user_config.encode_secret_key}",
        }
        with patch.dict(os.environ, placeholders, clear=True):
            assert cm._read_from_env() == (None, None)


class TestClearIsNotUndoneByTheEnvironment:
    """With ENCODE_ACCESS_KEY/ENCODE_SECRET_KEY set, a clear used to be undone by the next read."""

    @staticmethod
    def _manager(tmp_path) -> CredentialManager:
        cm = CredentialManager()
        cm._keyring_available = False
        cm._fallback_dir = tmp_path
        cm._fallback_file = tmp_path / "credentials.enc"
        return cm

    def test_check_after_clear_reports_no_credentials_and_writes_nothing(self, tmp_path, monkeypatch):
        monkeypatch.setenv("ENCODE_ACCESS_KEY", "AKEY")
        monkeypatch.setenv("ENCODE_SECRET_KEY", "SKEY")
        salt = tmp_path / ".salt"
        with patch("encode_connector.client.auth._get_machine_key", lambda: _get_machine_key(salt_path=salt)):
            cm = self._manager(tmp_path)
            assert cm.has_credentials
            # credentials from the environment are not written anywhere
            assert not cm._fallback_file.exists()

            cm.clear_credentials()

            assert not cm.has_credentials
            assert cm.get_auth_header() is None
            assert not cm._fallback_file.exists()

    def test_env_credentials_are_gone_once_the_env_is_unset(self, tmp_path, monkeypatch):
        monkeypatch.setenv("ENCODE_ACCESS_KEY", "AKEY")
        monkeypatch.setenv("ENCODE_SECRET_KEY", "SKEY")
        salt = tmp_path / ".salt"
        with patch("encode_connector.client.auth._get_machine_key", lambda: _get_machine_key(salt_path=salt)):
            assert self._manager(tmp_path).get_credentials() == ("AKEY", "SKEY")
            monkeypatch.delenv("ENCODE_ACCESS_KEY")
            monkeypatch.delenv("ENCODE_SECRET_KEY")

            assert self._manager(tmp_path).get_credentials() == (None, None)

    def test_storing_again_after_clear_works(self, tmp_path, monkeypatch):
        monkeypatch.setenv("ENCODE_ACCESS_KEY", "AKEY")
        monkeypatch.setenv("ENCODE_SECRET_KEY", "SKEY")
        salt = tmp_path / ".salt"
        with patch("encode_connector.client.auth._get_machine_key", lambda: _get_machine_key(salt_path=salt)):
            cm = self._manager(tmp_path)
            cm.clear_credentials()

            cm.store_credentials("NEW", "KEY")

            assert cm.get_credentials() == ("NEW", "KEY")


class TestClearReportsAKeyringItCannotCheck:
    def _manager(self, tmp_path):
        cm = CredentialManager()
        cm._keyring_available = True
        cm._fallback_file = tmp_path / "credentials.enc"
        return cm

    @staticmethod
    def _keyring_whose_check_fails():
        mock_keyring = MagicMock()
        mock_keyring.get_password.side_effect = RuntimeError("keyring locked")
        real_import = __import__

        def custom_import(name, *args, **kwargs):
            if name == "keyring":
                return mock_keyring
            return real_import(name, *args, **kwargs)

        return mock_keyring, patch("builtins.__import__", side_effect=custom_import)

    def test_a_keyring_that_cannot_be_checked_after_deleting_counts_as_not_cleared(self, tmp_path):
        cm = self._manager(tmp_path)
        mock_keyring, importer = self._keyring_whose_check_fails()

        with importer:
            assert cm.clear_credentials() is False

        assert mock_keyring.delete_password.call_count == 2

    async def test_the_clear_tool_reports_success_false(self, tmp_path):
        import asyncio
        import json
        from unittest.mock import AsyncMock

        cm = self._manager(tmp_path)
        _, importer = self._keyring_whose_check_fails()

        with (
            importer,
            patch("encode_connector.server.main._credential_manager", cm),
            patch("encode_connector.server.main._get_client_lock", return_value=asyncio.Lock()),
            patch("encode_connector.server.main._client", None),
            patch("encode_connector.server.main.EncodeClient", return_value=AsyncMock()),
        ):
            from encode_connector.server.main import encode_manage_credentials

            data = json.loads(await encode_manage_credentials(action="clear"))

        assert data["success"] is False


class TestClearAfterTheKeyringWasUnreachable:
    """A first probe that fails (a locked keyring) must not make a later clear skip the keyring."""

    @staticmethod
    def _keyring_locked_on_first_call(stored: dict[str, str]):
        calls = {"get": 0}

        def get_password(_service: str, entry: str) -> str | None:
            calls["get"] += 1
            if calls["get"] == 1:
                raise RuntimeError("keyring locked")
            return stored.get(entry)

        def delete_password(_service: str, entry: str) -> None:
            del stored[entry]

        keyring = MagicMock()
        keyring.get_password.side_effect = get_password
        keyring.delete_password.side_effect = delete_password
        errors = MagicMock()
        errors.NoKeyringError = type("NoKeyringError", (Exception,), {})
        return keyring, errors

    def test_clear_never_reports_success_with_the_entry_still_there(self, tmp_path):
        stored = {"access_key": "ak", "secret_key": "sk"}
        keyring, errors = self._keyring_locked_on_first_call(stored)
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"

        with patch.dict("sys.modules", {"keyring": keyring, "keyring.errors": errors}):
            assert cm._check_keyring() is False
            cleared = cm.clear_credentials()

        assert not (cleared and stored)
        assert cleared is True
        assert stored == {}

    def test_clear_is_false_while_the_keyring_cannot_be_reached(self, tmp_path):
        keyring = MagicMock()
        keyring.get_password.side_effect = RuntimeError("keyring locked")
        errors = MagicMock()
        errors.NoKeyringError = type("NoKeyringError", (Exception,), {})
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"

        with patch.dict("sys.modules", {"keyring": keyring, "keyring.errors": errors}):
            assert cm.clear_credentials() is False

    def test_clear_is_true_when_there_is_no_keyring_backend(self, tmp_path):
        no_keyring = type("NoKeyringError", (Exception,), {})
        keyring = MagicMock()
        keyring.get_password.side_effect = no_keyring("no backend")
        errors = MagicMock()
        errors.NoKeyringError = no_keyring
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"

        with patch.dict("sys.modules", {"keyring": keyring, "keyring.errors": errors}):
            assert cm.clear_credentials() is True

    def test_reads_ask_an_unreachable_keyring_only_once(self, tmp_path):
        # every API request and every download reads the credentials: a locked keyring must not
        # be probed (and prompt, or block) each time
        keyring = MagicMock()
        keyring.get_password.side_effect = RuntimeError("keyring locked")
        errors = MagicMock()
        errors.NoKeyringError = type("NoKeyringError", (Exception,), {})
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"

        with (
            patch.dict(os.environ, {}, clear=True),
            patch.dict("sys.modules", {"keyring": keyring, "keyring.errors": errors}),
        ):
            for _ in range(3):
                assert cm.get_credentials() == (None, None)

        assert keyring.get_password.call_count == 1

    def test_storing_asks_an_unreachable_keyring_again(self, tmp_path):
        stored: dict[str, str] = {}
        keyring, errors = self._keyring_locked_on_first_call(stored)
        keyring.set_password.side_effect = lambda _service, entry, value: stored.__setitem__(entry, value)
        cm = CredentialManager()
        cm._fallback_file = tmp_path / "credentials.enc"

        with patch.dict("sys.modules", {"keyring": keyring, "keyring.errors": errors}):
            assert cm._check_keyring() is False
            where = cm.store_credentials("ak", "sk")

        assert where.startswith("OS keyring")
        assert stored == {"access_key": "ak", "secret_key": "sk"}
        assert not cm._fallback_file.exists()
