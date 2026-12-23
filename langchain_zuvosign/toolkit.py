"""All ZuvoSign tools in one toolkit."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import ConfigDict, Field, PrivateAttr

from ._core import Approver, ZuvoSignActions
from .tools import ZuvoSignCreateDraft, ZuvoSignDownload, ZuvoSignSendDraft, ZuvoSignStatus, ZuvoSignVerify

__all__ = ["ZuvoSignToolkit"]


class ZuvoSignToolkit(BaseToolkit):
    """The ZuvoSign tools, sharing one client, one approval step and the folders they may use.

    Args:
        client: a ``zuvosign.ZuvoSign``. Without one, a client is made from ``ZUVOSIGN_API_KEY``.
        files_dir: the only folder the tools may read PDF files from.
        download_dir: where downloads are saved (default: ``files_dir``).
        approve: called with the draft as ZuvoSign has it, just before sending. Only ``True`` sends. Without it the
            toolkit has no send tool, and drafts are sent by the person on the website.

    Example:
        .. code-block:: python

            from zuvosign import ZuvoSign
            from langchain_zuvosign import ZuvoSignToolkit, ask_in_terminal

            toolkit = ZuvoSignToolkit(client=ZuvoSign(), files_dir="./contracts", approve=ask_in_terminal)
            tools = toolkit.get_tools()
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: Any = Field(default=None, exclude=True)
    files_dir: str | None = None
    download_dir: str | None = None
    approve: Approver | None = Field(default=None, exclude=True)
    _actions: ZuvoSignActions | None = PrivateAttr(default=None)

    def actions(self) -> ZuvoSignActions:
        """The shared actions object (one per toolkit, so drafts made by its tools can be sent by its send tool)."""
        if self._actions is None:
            from zuvosign import ZuvoSign

            self._actions = ZuvoSignActions(client=self.client or ZuvoSign(), files_dir=self.files_dir, download_dir=self.download_dir, approve=self.approve)
        return self._actions

    def get_tools(self) -> list[BaseTool]:
        a = self.actions()
        tools: list[BaseTool] = [ZuvoSignCreateDraft(actions=a)]
        if self.approve is not None:
            tools.append(ZuvoSignSendDraft(actions=a))
        tools += [ZuvoSignStatus(actions=a), ZuvoSignDownload(actions=a), ZuvoSignVerify(actions=a)]
        return tools
