"""Shared fixtures: the stand-in server (reset for each test) and a folder of PDFs."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import client, server  # noqa: E402
from mock_server import PDF, Mock  # noqa: E402

from langchain_zuvosign import ZuvoSignActions  # noqa: E402


@pytest.fixture
def mock() -> Iterator[Mock]:
    server().reset()
    yield server()


@pytest.fixture
def folder(tmp_path: os.PathLike[str]) -> str:
    d = os.path.join(os.fspath(tmp_path), "contracts")
    os.makedirs(d)
    with open(os.path.join(d, "offer-letter.pdf"), "wb") as f:
        f.write(PDF)
    with open(os.path.join(d, "notes.txt"), "wb") as f:
        f.write(b"not a pdf")
    with open(os.path.join(d, "fake.pdf"), "wb") as f:
        f.write(b"MZ this is not a pdf")
    return d


@pytest.fixture
def actions(mock: Mock, folder: str) -> ZuvoSignActions:
    return ZuvoSignActions(client=client(), files_dir=folder, approve=lambda s: True)
