"""Shared test setup."""

import pytest

from encode_connector.client.encode_client import EncodeClient


@pytest.fixture
def real_head():
    """Request this fixture to let EncodeClient._head_location run against a mocked HTTP client."""


@pytest.fixture(autouse=True)
def _no_live_head(request, monkeypatch):
    """Keep list_files offline in tests that mock only _request.

    list_files resolves an accession's dataset path with a HEAD request. Without this stub, a test
    that mocks _request alone would send that HEAD to encodeproject.org. The stub answers as a HEAD
    without a redirect does, so the path falls back to /experiments/<accession>/.
    """
    if "real_head" in request.fixturenames:
        return

    async def _no_redirect(self, path):
        return None

    monkeypatch.setattr(EncodeClient, "_head_location", _no_redirect)
