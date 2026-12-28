"""Network deny by default, even when the developer has a provider key."""

import pytest

from verificarsite import network


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    async def denied(*args, **kwargs):
        raise AssertionError("Unexpected external I/O")

    monkeypatch.delenv("VT_API_KEY", raising=False)
    monkeypatch.setattr(network.dns.asyncresolver, "resolve", denied)
