"""ZuvoSign tools for LangChain agents.

Each tool is a ``BaseTool`` with a Pydantic input schema. They share one :class:`ZuvoSignActions` object, which holds
the ZuvoSign client, the folders the tools may use and the approval step. Use :class:`ZuvoSignToolkit` to get them
together; it leaves the send tool out when no approval step is given.
"""

from __future__ import annotations

from typing import Any, Literal

from langchain_core.tools import BaseTool, ToolException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from zuvosign import ZuvoSignError

from ._core import ToolRefused, ZuvoSignActions

__all__ = [
    "Person",
    "ZuvoSignCreateDraft",
    "ZuvoSignDownload",
    "ZuvoSignSendDraft",
    "ZuvoSignStatus",
    "ZuvoSignVerify",
]


def _run(fn: Any, *args: Any, **kwargs: Any) -> str:
    """Runs one action. A refusal or an API error goes back to the model as text, never as a crash."""
    try:
        return str(fn(*args, **kwargs))
    except ToolRefused as e:
        raise ToolException(str(e)) from None
    except ZuvoSignError as e:  # a safe message and a code, never the key
        raise ToolException(f"ZuvoSign answered: {e}" + (f" ({e.code})" if e.code else "")) from None


class _ZuvoSignTool(BaseTool):
    """What every ZuvoSign tool shares."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    actions: ZuvoSignActions = Field(exclude=True)
    handle_tool_error: bool = True

    @model_validator(mode="before")
    @classmethod
    def _default_actions(cls, data: Any) -> Any:
        """Without ``actions``, a client is made from ZUVOSIGN_API_KEY (and the folders, if given)."""
        if isinstance(data, dict) and data.get("actions") is None:
            from zuvosign import ZuvoSign

            data = dict(data)
            data["actions"] = ZuvoSignActions(
                client=data.pop("client", None) or ZuvoSign(),
                files_dir=data.pop("files_dir", None),
                download_dir=data.pop("download_dir", None),
                approve=data.pop("approve", None),
            )
        return data


class Person(BaseModel):
    """A person on a request."""

    name: str = Field(min_length=1, max_length=100, description="The person's full name.")
    email: str = Field(min_length=3, max_length=254, description="The person's email address.")


class CreateDraftInput(BaseModel):
    title: str = Field(min_length=1, max_length=150, description="The request's title, shown to the signers.")
    signers: list[Person] = Field(min_length=1, max_length=12, description="The people who sign, in signing order.")
    file_name: str = Field(min_length=1, max_length=255, description="The PDF's file name in the folder this tool may read, for example offer-letter.pdf.")
    message: str | None = Field(default=None, max_length=2000, description="A short message shown in the invitation.")
    cc: list[Person] | None = Field(default=None, max_length=10, description="People who get a copy of the signed PDF.")
    in_order: bool = Field(default=False, description="True: people sign one after another, in the order given. False: all at once.")


class EnvelopeInput(BaseModel):
    envelope_id: str = Field(min_length=36, max_length=36, description="The request id, env_ and 32 letters and digits.")


class DownloadInput(EnvelopeInput):
    file: Literal["signed", "original", "audit_trail"] = Field(default="signed", description="signed (the default), original or audit_trail.")


class VerifyInput(BaseModel):
    file_name: str = Field(min_length=1, max_length=255, description="The signed PDF's file name in the folder this tool may read.")


class ZuvoSignCreateDraft(_ZuvoSignTool):
    """Make a draft request for signature from a PDF. Nobody is emailed."""

    name: str = "zuvosign_create_draft"
    description: str = (
        "Makes a draft request for signature from a PDF in the allowed folder, with a signature box and a date for each "
        "signer at the bottom of the last page. Nobody is emailed. Afterwards show the person the title, every signer "
        "and the message; sending is a separate step that the person must approve."
    )
    args_schema: type[BaseModel] = CreateDraftInput

    def _run(
        self,
        title: str,
        signers: list[Any],
        file_name: str,
        message: str | None = None,
        cc: list[Any] | None = None,
        in_order: bool = False,
        run_manager: Any = None,
    ) -> str:
        return _run(self.actions.create_draft, title, signers, file_name, message=message, cc=cc, in_order=in_order)


class ZuvoSignSendDraft(_ZuvoSignTool):
    """Send a draft made by zuvosign_create_draft, after the person approves it."""

    name: str = "zuvosign_send_draft"
    description: str = (
        "Sends a draft made in this conversation by zuvosign_create_draft. Before anything is sent, the person sees the "
        "draft as ZuvoSign has it and must approve it; if they do not, nothing is sent. Call it only after the person "
        "asked to send."
    )
    args_schema: type[BaseModel] = EnvelopeInput

    def _run(self, envelope_id: str, run_manager: Any = None) -> str:
        return _run(self.actions.send_draft, envelope_id)


class ZuvoSignStatus(_ZuvoSignTool):
    """Where a request stands."""

    name: str = "zuvosign_status"
    description: str = "Shows where a ZuvoSign request stands: its status and each person's step. Reads only."
    args_schema: type[BaseModel] = EnvelopeInput

    def _run(self, envelope_id: str, run_manager: Any = None) -> str:
        return _run(self.actions.status, envelope_id)


class ZuvoSignDownload(_ZuvoSignTool):
    """Save the signed PDF, the original or the audit trail."""

    name: str = "zuvosign_download"
    description: str = "Saves a request's signed PDF (or the original, or the audit trail) into the download folder. Never replaces a file."
    args_schema: type[BaseModel] = DownloadInput

    def _run(self, envelope_id: str, file: str = "signed", run_manager: Any = None) -> str:
        return _run(self.actions.download, envelope_id, file)


class ZuvoSignVerify(_ZuvoSignTool):
    """Check the signatures in a signed PDF."""

    name: str = "zuvosign_verify_pdf"
    description: str = (
        "Checks the signatures in a signed PDF from the allowed folder: whether it changed after signing, who signed and when. The file is not kept."
    )
    args_schema: type[BaseModel] = VerifyInput

    def _run(self, file_name: str, run_manager: Any = None) -> str:
        return _run(self.actions.verify, file_name)
