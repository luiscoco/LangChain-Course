"""Shared pytest setup for this folder. pytest loads conftest.py by itself."""
import os
import socket

import pytest

LOCAL = ("127.0.0.1", "::1", "localhost")


def pytest_collection_modifyitems(config, items):
    """Skip tests marked live, unless you run with RUN_LIVE=1."""
    if os.getenv("RUN_LIVE") == "1":
        return
    skip = pytest.mark.skip(reason="live test: set RUN_LIVE=1 to run it")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(autouse=True)
def no_network(request, monkeypatch):
    """Every test runs offline with a dummy key, unless it is marked live."""
    if "live" in request.keywords:
        return
    real_connect = socket.socket.connect

    def guarded_connect(sock, address):
        host = address[0] if isinstance(address, tuple) else address
        if host not in LOCAL:
            raise RuntimeError(f"Network blocked in tests: {host}. "
                               "Use a fake model.")
        return real_connect(sock, address)

    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "blocked-in-tests")
