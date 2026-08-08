---
name: commit
description: Sync CLAUDE.md with the current state of the repo, then stage and commit whatever has changed. Use when the user asks to "commit", "/commit", or wants CLAUDE.md brought up to date before committing.
---

# Commit (with CLAUDE.md sync)

This skill has two phases, always in this order: **sync docs, then commit.**

## 1. Sync CLAUDE.md to reality

Before touching git, verify CLAUDE.md still describes the project accurately:

1. Run `git status` and `git diff` (and `git diff --stat HEAD` if useful) to see everything that changed since the last commit, tracked and untracked.
2. Re-read CLAUDE.md fully.
3. Compare it against the actual current code — file list, `parameters.py`, `box.py` (function names/responsibilities), any new/removed files, and the "Project status" narrative (e.g. whether the lid has been built yet, whether `main.py` is still a stale placeholder).
4. Update CLAUDE.md wherever it's stale:
   - Architecture section: function names, what each does, new files added, files removed.
   - Project status narrative: what's built vs. not-yet-built.
   - build123d gotchas list: only add a new entry if something genuinely new and non-obvious was learned this session (a hidden constraint, numerical edge case, or workaround) — don't pad it.
   - Commands section: only if the run/build/export workflow actually changed.
5. If CLAUDE.md already matches reality, make no edit — don't churn the file for the sake of it.

Keep edits factual and terse, matching the existing doc's voice. Don't add commentary about "the current task" — CLAUDE.md describes the project as it stands, not the history of how it got there.

## 2. Stage and commit

Follow the repo's standard git safety rules (see top-level instructions): never `-A`/`.`, review staged content, use a heredoc for the message, never push unless asked, never amend unless asked, never skip hooks.

1. Run `git status` (and `git diff` on anything already staged) to see the full set of changes.
2. Stage the specific files that make up this unit of work — code changes plus the CLAUDE.md update from phase 1, if any. Exclude generated/gitignored output (`exports/`, `.venv/`, `__pycache__/`).
3. Draft a concise commit message focused on *why*, following this repo's existing log style (see `git log`). If CLAUDE.md was updated, mention that it was synced to match the code, but the primary message should describe the actual code change — don't let the doc sync overshadow the real change.
4. Commit with the message via heredoc, ending with:
   ```
   Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
   ```
5. Run `git status` after to confirm a clean tree.
6. If a pre-commit hook fails, fix the underlying issue, re-stage, and make a new commit — never `--no-verify`.

Do not push. Report what was committed (and whether CLAUDE.md needed changes) in one or two sentences.
