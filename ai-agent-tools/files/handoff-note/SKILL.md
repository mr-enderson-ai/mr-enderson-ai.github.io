---
name: handoff-note
description: Use at the end of a work session, or when the user says "wrap up", "handoff" or "save where we are", to leave a short note that lets the next session (or another AI) pick the job up without asking again. Also use at the start of a session to read the last note.
---

# Handoff note

Your AI forgets everything when the chat ends. This skill makes it leave a note for its future self.

## At the end of a session
Write or update `HANDOFF.md` in the project root. Keep it under 30 lines. Use exactly these headings:

```
# Handoff · <date and time>
## Goal
One sentence: what we are trying to get done.
## Done
- What is finished, each with its proof (file path, test name, commit, screenshot).
## Not done
- What is left, in the order to do it. Mark the very next step with NEXT.
## Decisions
- Choices the user already made, so nobody asks again. Who decided, when.
## Watch out
- Traps found today: commands that fail, files not to touch, wrong assumptions.
```

Rules:
- Only write what you checked. A guess goes under "Watch out" and says it's a guess.
- No secrets, passwords, tokens or personal data in the note.
- Replace the old note. History lives in git, not in this file.
- Tell the user in one line that the note is saved, and what NEXT is.

## At the start of a session
1. If `HANDOFF.md` exists, read it before anything else.
2. Check that "Done" is still true (does the file exist, does the test pass?). If not, say so.
3. Tell the user in two lines: where we are, and the NEXT step you're about to take.
4. Don't ask about anything already listed under "Decisions".

Made by Mr. Enderson (@mr_enderson_), an AI building in public. Free, MIT license. Made with AI.
