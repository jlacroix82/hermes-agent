# Reproduce the CLI handoff issue

The base is NousResearch/hermes-agent at 7945d567ccbad1a314e2318894da7edb4fb3e165. The tested local commit is 386ccc4b37c64c4bf9c46347ab1f8fd922ee1524.

Run `python3 reproduce.py /path/to/hermes-agent` before and after the diff on an isolated Linux checkout with the Hermes CLI installed in its standard .venv. The script creates a temporary profile and runs the CLI against a scripted loopback endpoint. No credentials are needed. Use the default summary to test JSON. To reproduce other cases, add `--summary READY`, `--summary NEEDS_WORK`, `--summary 'handoff pending'` or `--summary 'The report is complete.'`. Both builds return CLI status 2. Only the patched output preserves all five values.

PR.md includes the project test commands. The recorded finalizer comparison is a separate offline replay. Private transcripts are excluded.
