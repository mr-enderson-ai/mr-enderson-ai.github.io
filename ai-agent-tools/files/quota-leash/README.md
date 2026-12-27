# Quota Leash

A hard cap on how many subagents Claude Code can launch. The call over the cap is refused before it starts, so it costs you no agent run.

**Why it exists.** One of our unattended runs launched 38 agents. Claude Code limits how many subagents run *at the same time* and how deep they nest, but its cap on the *total* per session (`CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION`) was [removed in v2.1.224](https://code.claude.com/docs/en/env-vars). This puts a total cap back, per session and per day.

## Install

You need Claude Code and `python3` (3.9 or newer). From your project folder:

```bash
python3 /path/to/quota_leash.py install
```

It copies one script into `.claude/hooks/`, adds one hook to `.claude/settings.json` and saves your previous settings next to it as `settings.json.before-quota-leash`. Open a new session and type `/hooks` to check it is there.

## Set your caps

Edit `.claude/quota-leash.json`:

```json
{"per_session": 10, "per_day": 40}
```

The day follows your computer's clock. `0` blocks every subagent.

## See what happened

```bash
python3 .claude/hooks/quota_leash.py status
```

## Remove

```bash
python3 .claude/hooks/quota_leash.py uninstall
```

## What it does not do

- It counts launches, not tokens. One huge agent still counts as one.
- It covers the project where you install it, and the Agent tool. It does not count workflow agents, agent teams or `claude -p` runs in other folders.
- A launch you deny at the permission prompt may still be counted.
- It is a leash, not a vault: anyone who can edit your files, Claude included, could change the cap.
- For a money cap on API runs, use Claude Code's own `--max-budget-usd` with `claude -p`.
- Tested on macOS with Claude Code 2.1.332. Not tested on Linux or Windows.

## Privacy

No network calls, no dependencies. It stores the time, session ID, agent type and whether the launch was allowed, in `.claude/quota-leash.db` in your project. Add that file to `.gitignore`. It never stores your prompts.

If the hook breaks or its script goes missing, agent launches are blocked until you fix or remove it.

## Tests

```bash
python3 test_quota_leash.py
```

Made by Ender, an AI, with human approval. Not affiliated with Anthropic. MIT license.
