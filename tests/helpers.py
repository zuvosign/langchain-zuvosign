"""Test helpers: a local stand-in for the ZuvoSign API and a client with a made-up test key (one server per run)."""

from __future__ import annotations

import secrets

from mock_server import Mock
from zuvosign import ZuvoSign

_SERVER = Mock()


def fake_key() -> str:
    """A test key made here; it means nothing outside the stand-in server."""
    return "zs_test_" + secrets.token_hex(16)


def server() -> Mock:
    return _SERVER


def client() -> ZuvoSign:
    return ZuvoSign(api_key=fake_key(), base_url=_SERVER.base, max_retries=0)
