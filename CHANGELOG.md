# Changelog

## 0.1.0 (23 Dec 2026)

- First version: `ZuvoSignToolkit` with five tools (`zuvosign_create_draft`, `zuvosign_send_draft`, `zuvosign_status`,
  `zuvosign_download`, `zuvosign_verify_pdf`) over the `zuvosign` Python library.
- Nothing is sent without the approval step returning `True`; no approval step, no send tool.
- Files only from the folder you give; downloads never replace a file.
- LangChain's standard unit and integration tests for tools.
