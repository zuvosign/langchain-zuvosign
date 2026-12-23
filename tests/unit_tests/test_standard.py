"""LangChain's own standard unit tests (langchain-tests), for every ZuvoSign tool."""

from __future__ import annotations

from typing import Any

from helpers import client, fake_key
from langchain_core.tools import BaseTool
from langchain_tests.unit_tests import ToolsUnitTests

from langchain_zuvosign import ZuvoSignActions, ZuvoSignCreateDraft, ZuvoSignDownload, ZuvoSignSendDraft, ZuvoSignStatus, ZuvoSignVerify

ENV = "env_" + "a" * 32
_KEY = fake_key()


class _Base(ToolsUnitTests):
    tool_class: type[BaseTool]
    example: dict[str, Any] = {"envelope_id": ENV}

    @property
    def tool_constructor(self) -> type[BaseTool]:
        return self.tool_class

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"actions": ZuvoSignActions(client=client(), files_dir=".", approve=lambda s: False)}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return self.example

    @property
    def init_from_env_params(self) -> tuple[dict[str, str], dict[str, Any], dict[str, Any]]:
        return {"ZUVOSIGN_API_KEY": _KEY}, {}, {"name": self.tool_class.model_fields["name"].default}


class TestCreateDraftStandard(_Base):
    tool_class = ZuvoSignCreateDraft
    example = {"title": "Offer letter", "signers": [{"name": "Lena Ortiz", "email": "lena.ortiz@example.com"}], "file_name": "offer-letter.pdf"}


class TestSendDraftStandard(_Base):
    tool_class = ZuvoSignSendDraft


class TestStatusStandard(_Base):
    tool_class = ZuvoSignStatus


class TestDownloadStandard(_Base):
    tool_class = ZuvoSignDownload
    example = {"envelope_id": ENV, "file": "audit_trail"}


class TestVerifyStandard(_Base):
    tool_class = ZuvoSignVerify
    example = {"file_name": "signed.pdf"}
