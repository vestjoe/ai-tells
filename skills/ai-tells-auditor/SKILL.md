---
name: ai-tells-auditor
description: Reviews a draft for AI tells, unsupported claims, and awkward writing. Use for a report on a file or pasted text, questions about sounding robotic or wordy, and Vale reviews. Ranks suggestions using the source, voice, and purpose of the piece. Leaves the original alone and hands requested edits to ai-tells-editor.
argument-hint: "<file, folder, or pasted text>"
---

# AI tells auditor

Find the passages that sound formulaic and say how to improve them. Style alone can't tell you who wrote a piece.

1. **Vale** flags stock wording, filler, hedges and patterns in punctuation or rhythm. It gives exact line and column numbers.
2. **A judgment pass** looks for unsupported claims and problems with the argument or structure. The checklist is in `references/review-prompt.md`.
3. **A voice check** compares the draft with a profile only on request.

Read `references/standard.md` first. If `${CLAUDE_SKILL_DIR}` is unset, use the folder containing this SKILL.md. To run the editor, follow `../ai-tells-editor/SKILL.md`.

Review only when asked. Report your findings and leave the text alone, including short messages pasted into chat. Ask for the text if the request omits it.

## 1. Get the text

- **Files or folders:** use the paths as given. The config covers `.md` and `.txt`.
- **Pasted text:** pipe it to the script on stdin. It's linted as Markdown.
- **Other formats** such as `.docx` or a Google Doc need a scratch copy. Extract the prose to Markdown and lint that file. Quote the original when you report.

## 2. Run Vale

```bash
<skill-dir>/scripts/audit.sh path/to/draft.md            # one line per finding
<skill-dir>/scripts/audit.sh --min=warning docs/         # skip suggestions on a large tree
cat <<'EOF' | <skill-dir>/scripts/audit.sh               # pasted text
...
EOF
```

`<skill-dir>` is the folder this file is in. The script uses this skill's own `.vale.ini`, so a project's Vale config doesn't change the result. On first run it fetches the pinned third-party packs with `vale sync`, which needs network access.

Each finding is one line:

```
LINE:START-END [level] Rule match="text" replace_with="..." msg="..."
```

Exit codes: `0` no errors, `1` at least one error-level finding (normal for a draft), `2` Vale failed or a path doesn't exist, `3` Vale isn't installed. On `3`, tell the user how to install it (`brew install vale`, or https://vale.sh/docs/install) and ask before installing anything yourself.

## 3. Make sense of the hits

Raw Vale output repeats itself and flags text that's fine. Turn it into a short list a writer can act on:

<!-- vale off -->
- **Merge overlaps.** The `Custom` rules and the packs often flag the same span (`Custom.StockAdjective` and `ai-tells.OverusedVocabulary` on the same word). Report each span once, in one section of the report. When the judgment pass already covers a span, leave it out of the Vale list.
- **Group repeats.** "`leverage` ×5 (lines 3, 9, 14, 22, 30)" is more useful than five entries.
- **Rank by level, then by how much the fix helps.** `error` items (service filler, praise for the question, "not just X but Y", "In summary") are rarely worth keeping. `suggestion` items (passives, hedges, one em dash) are often fine. Raise them only where the text reads flat or they cluster.
- **Treat a hit as a prompt, not a verdict.** "Robust" can be a real property of an estimator. "Studies show" is fine with a citation after it. "Implement" is the precise word in a spec. Reread the sentence, and drop the hit if the sentence says something specific. The standard's "AI tells" section names the hits to leave.
- **Note document-level signals.** `RuleOfThree`, `UniformSentences`, and `EmDashDensity` describe a pattern across the text, not one word. Report each as one pattern for the whole text.
<!-- vale on -->

## 4. The judgment pass

Read `references/review-prompt.md` and apply its twelve checks. Compare claims with any supplied source and look for missing details that matter. Distinguish contradictions from claims that need a source. Read for the intended reader. Can they follow the reasoning, picture the scene or answer the request? Quote the point where they might stumble and explain why.

## 5. Check the voice

Skip this step unless the user requested a profile. Find it as described in the standard. If the profile includes sample statistics, measure the draft with the command below. For pasted text, save it to a file in a scratch directory first.

```bash
<skill-dir>/../ai-tells-writer/scripts/voice_stats.py --json path/to/draft.md
```

Compare any measurements with the samples. Check layout and both habit lists by reading the draft. Under `## Voice`, quote an example of each gap that matters and explain its effect. An unusual number alone is a reason to look closer.

## 6. Report

For a short text, answer the question directly and give the few most useful findings. For a longer review, use the sections below that apply. Number findings across sections so the user can pick edits. Save a report file only if asked.

```markdown
## Summary
One or two sentences: how much autopilot the text shows and the biggest problem.

## Content and structure (judgment pass)
For each: item name, exact quote, the problem in one sentence, the fix or the question the writer must answer, and confidence.

## Wording (Vale)
Ranked and merged as in section 3. For each: line, quote, rule, suggested rewrite.

## Voice
Only when section 5 ran. For each gap: the draft's number or a quote, and the profile line it misses.

## Kept on purpose
Hits you judged fine in context, each with a one-line reason, so the writer knows you saw them.
```

Every suggested rewrite follows the standard's "The source" section. Where the fix needs a fact the draft doesn't give, such as a date, a number, or a name, write the placeholder or the question for the writer instead.

To turn a rule off for a passage the writer wants to keep, Vale reads HTML comments in Markdown:

```markdown
<!-- vale Custom.StockAdjective = NO -->
A robust estimator.
<!-- vale Custom.StockAdjective = YES -->
```

`<!-- vale off -->` and `<!-- vale on -->` turn every rule off. Mention these in the report when the writer wants to keep a flagged passage. Adding them changes the document, so that's the editor's job.

## 7. Hand off requested edits

Stop at the report unless the user explicitly asks for edits. A question about how a message sounds calls for a review alone.

For requested edits, pass the draft, findings, source and any requested voice to `../ai-tells-editor/SKILL.md`. If the user picked findings, mark them `[fix]` and pass along that scope. Keep the report in context unless the user asked for a file.

## What's in the config

`.vale.ini` turns on this repo's `Custom` style plus five pinned packs: vale-ai-tells (AI-writing patterns), proselint (clichés, redundancy), write-good (weasel words), and Microsoft and Google (sentence length, adverbs, jargon). It turns off pack rules that repeat another rule or whose hits don't need fixing, with a reason for each. Read it if a user asks why a rule did or didn't fire.
