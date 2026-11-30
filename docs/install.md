# Installing GROUNDTRUTH

GROUNDTRUTH ships as an **agent skill**. Claude Code or Codex is the user interface and supplies the language model. GROUNDTRUTH supplies the deterministic PMO engine. No API key, no server, no IT project.

| What | Where it lives |
|---|---|
| Skill (instructions + launcher) | `~/.claude/skills/groundtruth`, `~/.agents/skills/groundtruth`, or the plugin cache |
| Runtime (Python package) | `~/.groundtruth/venv`, created automatically on first use |
| Programme data | the user's workspace folder (SQLite file + their exports), never uploaded |

**Requirements:** macOS, Linux, or Windows with Git Bash/WSL; Python 3.11+ **or** [`uv`](https://docs.astral.sh/uv/) (uv fetches Python itself); access to GitHub, or an internal mirror (see below).

---

## Option 1: Claude Code plugin (recommended for Claude Code)

One command, auto-updates included:

```bash
claude plugin install groundtruth --marketplace larswillrich/groundtruth
```

Inside a running session, the same thing: `/plugin install groundtruth --marketplace larswillrich/groundtruth`.

The two-step form works on older versions too: `/plugin marketplace add larswillrich/groundtruth`, then `/plugin install groundtruth@groundtruth`.

Then say *"Run the GROUNDTRUTH demo"* or type `/groundtruth`.

## Option 2: One-line installer (Codex, Claude Code, or both)

```bash
curl -fsSL https://raw.githubusercontent.com/larswillrich/groundtruth/main/install.sh | sh
```

It detects Claude Code (`~/.claude/skills`) and Codex (`~/.agents/skills`), copies the skill, and pre-installs the runtime. [Read the script first](../install.sh); it is under 60 lines.

- **For a whole team, per repository:** `… | sh -s -- --project` installs into `./.claude/skills` and `./.agents/skills`. Commit those folders and everybody who opens the repo has the skill.
- **Pin a version:** `GROUNDTRUTH_REF=v0.2.0 sh install.sh`

In Codex: type `$groundtruth`, or just ask *"Run the GROUNDTRUTH demo"*.

## Option 3: Ask your agent

Paste this into Claude Code or Codex:

> Install the GROUNDTRUTH skill: download https://github.com/larswillrich/groundtruth, copy the folder `skills/groundtruth` into my personal skills folder (`~/.claude/skills/` for Claude Code, `~/.agents/skills/` for Codex), make `scripts/gt` executable and run `scripts/gt --version`.

---

## Rolling it out in an organisation

**Claude Code: pre-install for everybody** via managed settings (admin console, MDM or `managed-settings.json`):

```json
{
  "extraKnownMarketplaces": {
    "groundtruth": { "source": { "source": "github", "repo": "larswillrich/groundtruth" } }
  },
  "enabledPlugins": { "groundtruth@groundtruth": true }
}
```

Users get the plugin at their next session start. If you restrict marketplaces with `strictKnownMarketplaces`, allow this repo (or your fork).

**Codex: admin-wide skill.** Copy `skills/groundtruth` to `/etc/codex/skills/groundtruth`.

**Fork first.** Most enterprises fork the repo into their own GitHub/GitLab, review it, and point the commands above at the fork. Nothing else changes.

## Restricted networks

The launcher installs from, in this order:
1. **`GROUNDTRUTH_SOURCE`**, if set. Point it at a wheel on a share (`/mnt/tools/groundtruth-0.2.0-py3-none-any.whl`), a package on your internal index (`groundtruth==0.2.0` plus `PIP_INDEX_URL`/`UV_INDEX_URL`), or a local checkout.
2. The **plugin's bundled copy**, when installed as a Claude Code plugin. No extra download.
3. **GitHub** (`git+https://github.com/larswillrich/groundtruth@main`).

Dependencies are four common packages: `pydantic`, `pyyaml`, `jinja2`, `python-pptx`. Your Python mirror almost certainly has them.

Build a wheel for your share: `uv build --wheel` (or `python -m build`) in the repository.

## Updating and removing

- Plugin: `claude plugin update groundtruth`. The runtime follows the plugin version automatically.
- Installer: re-run the one-liner, then `~/.claude/skills/groundtruth/scripts/gt --upgrade`.
- Remove: delete the skill folder(s) and `~/.groundtruth`. Workspaces are plain folders; keep or delete them as you like.

## Data protection

- The engine runs locally and makes **no network calls**, except the optional `--llm` mode that calls the Anthropic API directly.
- With the skill, language understanding (reading transcripts, mapping exports) is done by the coding agent you already use, under your organisation's existing agreement for that tool.
- Everything the engine writes stays in the workspace: `groundtruth.db` and `out/`.
