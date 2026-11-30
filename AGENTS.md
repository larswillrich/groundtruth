# Working in this repository

- The product is the Python package in `src/groundtruth/` plus the agent skill in `skills/groundtruth/`.
- The skill is linked into `.claude/skills/` and `.agents/skills/`, so Claude Code and Codex pick it up when opened here.
- Dev setup: `uv venv && uv pip install -e ".[dev]"`, then `pytest`. The tests encode the Phoenix story; keep them green.
- Run `claude plugin validate .` after touching `.claude-plugin/` or `skills/`.
- Demo data in `demo/phoenix/` is synthetic. Regenerate with `python demo/phoenix/generate.py`.
- English everywhere: code, comments, docs.
