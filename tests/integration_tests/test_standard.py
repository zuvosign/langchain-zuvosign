"""LangChain's standard integration tests (langchain-tests), run against the local stand-in for the ZuvoSign API.

They call each tool the way an agent does (with a ToolCall and with plain arguments, sync and async). The send tool's
approval step answers no here, so nothing is ever sent by these tests.
"""

from __future__ import annotations

import os
import tempfile
from functools import lru_cache
from typing import Any

from helpers import client
from langchain_core.tools import BaseTool
from langchain_tests.integration_tests import ToolsIntegrationTests
from mock_server import PDF

from langchain_zuvosign import ZuvoSignActions, ZuvoSignCreateDraft, ZuvoSignDownload, ZuvoSignSendDraft, ZuvoSignStatus, ZuvoSignVerify


@lru_cache(maxsize=1)
def _setup() -> tuple[ZuvoSignActions, str]:
    d = tempfile.mkdtemp(prefix="zs-lc-")
    with open(os.path.join(d, "offer-letter.pdf"), "wb") as f:
        f.write(PDF)
    a = ZuvoSignActions(client=client(), files_dir=d, approve=lambda s: False)
    text = a.create_draft("Offer letter", [{"name": "Lena Ortiz", "email": "lena.ortiz@example.com"}], "offer-letter.pdf")
    eid = text.split("Request id: ")[1].split(".")[0]
    return a, eid


class _Base(ToolsIntegrationTests):
    tool_class: type[BaseTool]

    @property
    def tool_constructor(self) -> type[BaseTool]:
        return self.tool_class

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"actions": _setup()[0]}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"envelope_id": _setup()[1]}


class TestCreateDraftIntegration(_Base):
    tool_class = ZuvoSignCreateDraft

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"title": "Supplier agreement", "signers": [{"name": "Omar Haddad", "email": "omar.haddad@example.com"}], "file_name": "offer-letter.pdf"}


class TestSendDraftIntegration(_Base):
    tool_class = ZuvoSignSendDraft


class TestStatusIntegration(_Base):
    tool_class = ZuvoSignStatus


class TestDownloadIntegration(_Base):
    tool_class = ZuvoSignDownload


class TestVerifyIntegration(_Base):
    tool_class = ZuvoSignVerify

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"file_name": "offer-letter.pdf"}
