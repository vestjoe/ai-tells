---
name: ai-tells-writer
description: Draft from notes, an outline or a brief with optional voice guidance. Also build or update a private voice profile from writing samples. Use ai-tells-auditor for reviews and ai-tells-editor for requested edits.
argument-hint: "<notes> [voice]"
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/*) Bash(${CLAUDE_SKILL_DIR}/../ai-tells-auditor/scripts/*)
---

# Draft from notes

Use the request or `$ARGUMENTS`. Resolve skill references and scripts from this SKILL.md. If `${CLAUDE_SKILL_DIR}` is unset, use this folder in its place.

To build or update a voice profile, follow `references/build-voice.md` and stop there. Profiles live in `~/.claude/voices/` outside the repository.

For a draft, read the source and voice sections of `../ai-tells-auditor/references/standard.md`. Take the notes from the request or file. Ask for them if missing.

Write naturally for the intended reader. Organize the material as the piece needs. Preserve the meaning, required details, chronology and any order the user specifies. Use a voice profile only on request.

If one missing detail would materially improve the piece, ask a focused question. Include the answer in your source. If the user wants a draft now or can't answer, work with what you have.

Return one draft. For pasted notes, reply in chat. For a file, save `<notes-name>.draft.md` beside the notes. Follow any output instructions the user gives. Keep the notes intact.

Stop after the draft. Only if the user asks for a review or edits, follow the corresponding sibling SKILL.md with the draft, source and any requested voice. Keep a review separate from the draft.
