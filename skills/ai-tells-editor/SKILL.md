---
name: ai-tells-editor
description: Edit an existing draft when the user asks for changes, including selected findings from a review. Preserve the author's voice and check the edit against the source. Use ai-tells-auditor for feedback without edits.
argument-hint: "<draft> [notes] [voice]"
---

# Edit on request

Use the request or `$ARGUMENTS`. Resolve skill references and scripts from this SKILL.md if `${CLAUDE_SKILL_DIR}` is unset. Read `../ai-tells-auditor/references/standard.md`.

## Scope

Edit only what the user asks to change. For feedback or a coverage check alone, follow `../ai-tells-auditor/SKILL.md` and stop at the report.

Use the supplied notes and clarifications as the source, or the original draft if there are none. Keep the draft's voice unless the user asks for a different one.

Use any report the user supplies. When the user picks specific findings, limit changes to those findings. Accept numbers, descriptions and `[fix]` marks. If the selection is unclear, ask. For a general edit, use your judgment about which lines need work. Run the auditor only if the user also requests a review and you still need the report.

## Edit

Before changing a file, preserve the original as `<name>.orig.md` beside it. Use a fresh backup name if that path already exists. Edit the requested file in place unless the user specifies another destination. For pasted text, use a scratch directory for both copies.

Keep the strongest wording. Cut filler and repeats where the reader gains something. Preserve deliberate pauses, jokes and examples. Respect the author's headings, code, links, quotations and technical terms. Leave unrelated passages alone.

## Check

```bash
${CLAUDE_SKILL_DIR}/scripts/check_edit.py <name>.orig.md <name>.md [notes]
```

Use the actual backup and edit paths. When notes exist, pass them as the third argument, including any clarifications. Review each `FACT` and `CHECK` against the source. Correct unsupported changes within scope. Keep supported wording even if the script flags it. Flag unrelated problems separately.

Even with `new facts 0`, read the result against the source in both directions. Check who did what, negatives, uncertainty, quantities, cause and effect, and any lost detail. Confirm the requested changes and check for edits outside the selection. After a correction, check again.

If the user asks to verify Vale findings, run `../ai-tells-auditor/scripts/audit.sh` on the edit. Keep the original scope. A warning alone warrants no further edit.

## Reply

Show the edited text for a pasted draft. For a file, give the edited path and backup path. Briefly explain material changes and any unresolved questions. Provide a detailed change log or a claim-by-claim map only on request.
