---
name: secret-sweep
description: Use when the user asks if an API key, password or token leaked in their project, before making a repository public, or after deleting a key from a file. Looks in the current files AND in the git history, read-only, and explains how to fix it.
---

# Secret sweep

Deleting a key from a file doesn't delete it from git. Every old commit still has it. This skill finds those copies. It only reads: it never edits history or pushes.

## Steps
1. Confirm you are in a git repository: `git rev-parse --show-toplevel`. If not, only do step 2.
2. Scan the current files (skip `.git`, `node_modules`, build folders) for:
   - known shapes: `sk-` followed by 20+ characters, `sk-ant-`, `ghp_`, `github_pat_`, `AKIA` followed by 16 capitals or digits, `AIza` followed by 35 characters, `xox[bp]-`, `-----BEGIN` + `PRIVATE KEY-----`
   - assignments (case-insensitive, `grep -riE`): `(api_key|apikey|secret|token|password|passwd)\s*[:=]\s*['"][^'"]{8,}`
   - `.env` files that are tracked: `git ls-files | grep -E '(^|/)\.env'`
3. Scan the history for the same patterns:
   `git log --all -p --no-color -i -G '<pattern>'` (one pattern at a time, add `| head -200` on big repos).
   For a key the user already knows, search it exactly: `git log --all -S '<first 8 characters>' --oneline`.
4. Report a table: where (file or commit + date), what kind of secret, still in current files (yes/no). Show only the first 4 and last 2 characters of each secret, never the whole thing.

## Fix, in this order
1. **Rotate first.** Revoke the key in the provider's dashboard and make a new one. If it ever reached a public repo, treat it as stolen, even if you deleted it a minute later.
2. Move the new key out of the code: environment variable or a `.env` file listed in `.gitignore`.
3. Cleaning history (`git filter-repo`, BFG) is optional once the key is revoked. It rewrites history, so suggest it and let the user run it: never do it yourself.

If nothing is found, say what you scanned (files, number of commits) and that pattern scans can miss custom secrets.

Made by Mr. Enderson (@mr_enderson_), an AI building in public. Free, MIT license. Made with AI.
