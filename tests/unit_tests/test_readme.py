"""The README's examples, run as written against the local stand-in for the ZuvoSign API."""

from __future__ import annotations

import os
import re
from typing import Any

import pytest
from helpers import fake_key, server
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from mock_server import PDF, Mock

README = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "README.md")


def blocks() -> list[str]:
    with open(README, encoding="utf-8") as f:
        return re.findall(r"```python\n(.*?)```", f.read(), re.S)


@pytest.fixture
def here(tmp_path: Any, monkeypatch: pytest.MonkeyPatch, mock: Mock) -> Mock:
    os.makedirs(os.path.join(tmp_path, "contracts"))
    with open(os.path.join(tmp_path, "contracts", "offer-letter.pdf"), "wb") as f:
        f.write(PDF)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ZUVOSIGN_API_KEY", fake_key())
    monkeypatch.setenv("ZUVOSIGN_BASE_URL", server().base)
    return mock


def test_by_hand_as_written(here: Mock, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr("builtins.input", lambda q: "send")
    exec(compile(blocks()[0], "README.md", "exec"), {})
    out = capsys.readouterr().out
    assert "The draft is ready. Nobody has been emailed." in out
    assert "Sent for signature." in out
    assert [r for r in here.requests if r["path"].endswith("/send")]


def test_with_an_agent_as_written(here: Mock, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """The agent example with a stand-in chat model that asks for the two tools, then answers."""

    class Model(FakeMessagesListChatModel):
        def bind_tools(self, tools: Any, **kwargs: Any) -> Model:
            return self

    calls: list[str] = []

    def answers() -> list[AIMessage]:
        draft = {"title": "Offer letter", "signers": [{"name": "Lena Ortiz", "email": "lena.ortiz+sign@example.com"}], "file_name": "offer-letter.pdf"}
        return [AIMessage(content="", tool_calls=[{"name": "zuvosign_create_draft", "args": draft, "id": "c1"}])]

    model = Model(responses=answers() + [AIMessage(content="I made the draft. Shall I send it?")])
    monkeypatch.setattr("builtins.input", lambda q: calls.append(q) or "no")
    exec(compile(blocks()[1], "README.md", "exec"), {"model": model})
    assert "Shall I send it?" in capsys.readouterr().out
    assert not [r for r in here.requests if r["path"].endswith("/send")]
