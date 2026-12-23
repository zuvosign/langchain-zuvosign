# Security

Please tell us about a security problem in this package privately, by email to hello@zuvosign.com, with "Security"
in the subject. Do not open a public issue for it. Tell us what you found, how to reproduce it and which version you
used. We answer within a few working days.

What this package does to keep people and keys safe:

- Nothing is sent for signature unless the approval step you give returns exactly `True` for a summary read again
  from ZuvoSign. Without an approval step there is no send tool.
- Only drafts made by the same toolkit object can be sent; ids a model read in a document are refused.
- Files are read only from the folder you give, after resolving links; anything outside it, anything that is not a
  PDF and anything larger than the limit is refused before a request is made.
- Downloads are created new (never replacing a file), readable only by your user.
- Titles, names and messages from ZuvoSign go back to the model inside a block marked as data.
- The API key is used only by the `zuvosign` library, which sends it only over https and never prints it.
