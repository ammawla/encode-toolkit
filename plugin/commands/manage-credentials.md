---
name: manage-credentials
description: Store, check, or clear ENCODE API credentials for restricted data
---

Manage ENCODE API credentials for accessing unreleased or restricted datasets.

Use `encode_manage_credentials` with action "store" to save credentials (needs both `access_key` and `secret_key`), "check" to verify configuration, or "clear" to remove stored credentials. Credentials go to your OS keyring (macOS Keychain, Linux Secret Service, Windows Credential Locker), or, when no keyring is available, to the file `~/.encode_connector/credentials.enc`.

`ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` (set by the plugin's two credential options) take priority over stored credentials; they stay in memory and are never stored. The fallback file is readable only by your user account, but its key is derived from the machine and user name, so it does not protect the keys from someone who can read your files. "clear" checks that the stored credentials are gone and returns `success: false` when something is left. Keys stored while `ENCODE_ACCESS_KEY`/`ENCODE_SECRET_KEY` hold a key pair are used for this session only: from the next start the environment variables take priority, so unset them to use the stored keys (the store reply says so in `environment_note`).

Most ENCODE data is public and requires no authentication.
