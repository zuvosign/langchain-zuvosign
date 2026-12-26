# langchain-zuvosign

ZuvoSign tools for [LangChain](https://docs.langchain.com) agents. An agent can make a request for signature from a
PDF, send it **after a person approves it**, follow it, download the signed PDF and check the signatures in any signed
PDF.

ZuvoSign gives solo businesses and freelancers free unlimited eSign (fair use applies), and gives developers an eSignature
API. Signers need no account.

| Tool | What it does | Writes? |
|---|---|---|
| `zuvosign_create_draft` | Makes a draft from a PDF, with a signature box and a date for each signer at the bottom of the last page. Nobody is emailed. | a draft |
| `zuvosign_send_draft` | Sends a draft made in this conversation, only when your approval step says yes. Only there when you give one. | sends email |
| `zuvosign_status` | Where a request stands and each person's step. | no |
| `zuvosign_download` | Saves the signed PDF, the original or the audit trail. Never replaces a file. | a local file |
| `zuvosign_verify_pdf` | Checks the signatures in a signed PDF. The file is not kept. | no |

Python 3.11 or newer. It uses the official `zuvosign` Python library.

## Install

```bash
pip install langchain-zuvosign
```

## Your key

Make a test key (it starts with `zs_test_`) under Developers on zuvosign.com. A test key never emails anyone. Give the key the Download files permission too if you want to get the signed PDF.

```bash
export ZUVOSIGN_API_KEY=zs_test_...
```

Keep the key on your server. Never put it in a prompt.

## Try the tools by hand

Put a PDF called `offer-letter.pdf` in a folder called `contracts`, then:

```python
from langchain_zuvosign import ZuvoSignToolkit, ask_in_terminal

toolkit = ZuvoSignToolkit(files_dir="contracts", approve=ask_in_terminal)
tools = {tool.name: tool for tool in toolkit.get_tools()}

draft = tools["zuvosign_create_draft"].invoke(
    {
        "title": "Offer letter",
        "signers": [{"name": "Lena Ortiz", "email": "lena.ortiz+sign@example.com"}],
        "file_name": "offer-letter.pdf",
    }
)
print(draft)

request_id = draft.split("Request id: ")[1].split(".")[0]
print(tools["zuvosign_send_draft"].invoke({"envelope_id": request_id}))
print(tools["zuvosign_status"].invoke({"envelope_id": request_id}))
```

`ask_in_terminal` shows the draft as ZuvoSign has it and sends only when you type `send`. In test mode an address
with `+sign` before the @ signs by itself, so a moment later the status shows it signed and
`zuvosign_download` can save the signed PDF.

## With an agent

Install LangChain and the package of the chat model you use (any model that can call tools), then:

```python
from langchain.agents import create_agent
from langchain_zuvosign import ZuvoSignToolkit, ask_in_terminal

toolkit = ZuvoSignToolkit(files_dir="contracts", approve=ask_in_terminal)
agent = create_agent(model, tools=toolkit.get_tools())  # model: your chat model

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Send offer-letter.pdf to Lena Ortiz (lena.ortiz+sign@example.com) for signature.",
            }
        ]
    }
)
print(result["messages"][-1].content)
```

The agent makes the draft, tells the person what it will send, and calls the send tool; `ask_in_terminal` then asks
the person in the terminal. With LangChain's human in the loop middleware you can also pause before
`zuvosign_send_draft`; the approval step above still runs when the tool runs.

## Nothing is sent without a person's yes

- `zuvosign_create_draft` only makes a draft.
- `zuvosign_send_draft` asks your `approve` function first. It gets a `DraftSummary` read again from ZuvoSign just
  before sending (title, signers, people who get a copy, message, files, test or live mode, a link to review it on
  the website). Only the value `True` sends. An approver that fails counts as no.
- Without `approve`, the toolkit has no send tool. The person sends the draft on the website.
- Only drafts made by the same toolkit can be sent, so a model cannot send a request it read about in a document.
- One send per draft: the send carries an idempotency key made from the request id.

Write your own approval step for a web app or a chat app: it receives the summary and returns `True` only when the
person clicked yes.

```python
from langchain_zuvosign import DraftSummary


def approve(summary: DraftSummary) -> bool:
    return my_app.ask_person(summary.as_text())  # True only after the person clicked "Send"
```

## Files

- The tools read PDFs only from `files_dir`. Paths that leave it (`..`, absolute paths, links that point outside)
  are refused, and so is anything that is not a PDF or is larger than `max_file_mb` (25 by default).
- Downloads go to `download_dir` (default: `files_dir`), with the request id in the name, and never replace a file.
- Text people wrote (titles, names, messages) comes back inside a fenced data block marked as data, never as
  instructions.

## Errors

A refusal or an error from ZuvoSign goes back to the model as one plain sentence, for example
`ZuvoSign answered: [403] This key may not send requests. (missing_scope)`. Your key never appears in it.

## Links

- ZuvoSign developer docs: https://zuvosign.com/developers/docs
- The Python library: https://pypi.org/project/zuvosign/
- Security: see [SECURITY.md](SECURITY.md)

MIT licence.
