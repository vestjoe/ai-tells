# ai-tells

ai-tells gives Codex and Claude Code three writing skills. Start with your notes or a draft you already have. You decide when to ask for feedback and which suggestions to take.

The writer uses the facts in your notes. It can lead with what the next shift should do, even when you put that instruction last. It keeps the sequence of events straight and follows any order you specify. A [voice profile](#voices) is optional.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
  <img alt="The writer saves a draft beside a notes file or replies in chat for pasted notes. You can ask for feedback, request edits directly or choose fixes from a review. The editor backs up files before editing and returns pasted edits in chat. After a script checks for possible factual changes, the editor reads the revision against your notes or original draft. A voice profile is optional." src="assets/flow-light.svg">
</picture>

## Install

Drafting needs only the skills. Install Python 3 for edit checks and [Vale](https://vale.sh/docs/install) for reviews. Building a voice profile uses both.

```bash
brew install vale    # macOS
```

**Claude Code**

```
/plugin marketplace add vestjoe/ai-tells
/plugin install ai-tells@ai-tells
```

**Codex CLI**

```bash
codex plugin marketplace add vestjoe/ai-tells
codex plugin add ai-tells@ai-tells
```

For a manual install, copy all three skill folders together so each can find the others. Use `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code.

```bash
git clone https://github.com/vestjoe/ai-tells.git
mkdir -p ~/.agents/skills
cp -R ai-tells/skills/ai-tells-* ~/.agents/skills/
```

The first time the auditor runs, `vale sync` downloads the pinned rule packs. It needs network access for that step.

## Use

Ask in your own words or name `ai-tells-writer`, `ai-tells-auditor` or `ai-tells-editor` in Codex.

| Ask for | Example | What you get |
| --- | --- | --- |
| A draft | “Turn `notes.md` into a handover for the next shift.” | The writer saves one file, `notes.draft.md`. |
| A review | “Does this email sound robotic?” | The auditor quotes the lines that get in the way and suggests fixes. You keep the original text. |
| An edit | “Apply findings 1 and 3 to `handover.md`.” | The editor saves the original, makes just those changes and checks them against the source. |

In Claude Code you can also run a skill directly.

```
/ai-tells:ai-tells-writer notes/chapter4-outline.md
/ai-tells:ai-tells-writer notes/chapter4-outline.md my-voice
/ai-tells:ai-tells-auditor docs/launch-post.md
/ai-tells:ai-tells-editor drafts/chapter4.md notes/chapter4-outline.md
```

**Drafting.** Paste notes to get a draft in chat, or give the writer a file and it saves `<notes-name>.draft.md` beside it. If a missing detail would change the piece, the writer can ask one question. Ask for a draft now to skip the question. Essential gaps can stay as placeholders such as `[date]`. Drafting ends there unless you ask for more.

**Reviewing.** Ask for feedback on a file, folder or pasted text. The auditor uses Vale to find stock wording and reads for problems such as unsupported claims, unclear instructions and repeated openings. Supply the source if you want a comparison. You get the findings in chat unless you ask for a report file.

**Editing.** Ask for a general edit, specify a change directly or pick findings from a review. Paste a draft to get the edited text in chat. For a file, the editor saves the original as `<name>.orig.md` and chooses a fresh backup name if that one already exists. It edits in place unless you specify another destination.

For both kinds of edits, `check_edit.py` flags possible factual changes. The editor then compares the revision with your notes or, if you supplied none, the original draft. It checks for lost details, changes in meaning and unsupported claims even when the script finds nothing. You can ask for a detailed change log or a claim-by-claim comparison.

## Voices

By default, the writer chooses wording and rhythm for the reader and occasion. The editor keeps the voice in the draft. To use a profile, ask for it by name, including the bundled [plain](skills/ai-tells-writer/voices/plain.md) voice for everyday language.

To build your own, ask “Build a voice called `my-voice` from the files in `~/writing/samples/`.” The writer measures the samples, asks about layout and records habits to keep or avoid. The measurements describe the samples. You can vary sentence length and layout in each draft. The writer makes up fresh examples and checks the profile for copied runs of eight or more words.

Keep samples outside repositories. Profiles live in `~/.claude/voices/<name>.md` for both Codex and Claude Code, so they survive plugin updates. When you request a voice, the skills look there first and then in the bundled voices.

## Run Vale directly

From a clone of this repository, you can run the wording checks on their own.

```bash
skills/ai-tells-auditor/scripts/audit.sh draft.md              # one line per finding
skills/ai-tells-auditor/scripts/audit.sh --min=warning docs/   # warnings and errors only
skills/ai-tells-auditor/scripts/audit.sh --json draft.md       # Vale's JSON
pbpaste | skills/ai-tells-auditor/scripts/audit.sh             # the clipboard (macOS)
```

`audit.sh` exits 1 on an error-level finding, so it can serve as a CI gate. During a review, every finding is advice. The auditor considers the sentence in context before recommending a change.

## How it works

All three skills share [the standard](skills/ai-tells-auditor/references/standard.md) for preserving the source and using a voice. The auditor and editor also consult its guidance on AI tells.

## What's in the skills

### `skills/ai-tells-auditor/`

- `SKILL.md`: the steps for the audit. It reports and doesn't edit.
- `references/standard.md`: the shared standard that all three skills read.
- `.vale.ini`: turns on `Custom` and five packs, each pinned to a release:
  - [vale-ai-tells](https://github.com/tbhb/vale-ai-tells) checks for AI writing patterns.
  - [proselint](https://github.com/vale-cli/proselint): clichés and redundancy.
  - [write-good](https://github.com/vale-cli/write-good): weasel words.
  - [Microsoft](https://github.com/vale-cli/Microsoft) and [Google](https://github.com/vale-cli/Google): sentence length, adverbs, jargon, tense, and contractions.

  It also turns off pack rules that repeat another rule or whose hits don't need fixing, and says why for each.
- `styles/Custom/`: our rules, one YAML file each. Alerts from them start with `Custom.`. `vale sync` downloads the other folders in `styles/`, and git ignores them.
- `references/review-prompt.md`: the checklist for the judgment pass. It also works as a prompt for a person or another model.
- `scripts/audit.sh`: runs Vale with this config and prints one line per finding. It fetches the packs first if they're missing.

### `skills/ai-tells-writer/`

- `SKILL.md`: the drafting steps.
- `references/build-voice.md`: the steps for building a voice from samples.
- `voices/plain.md`: an optional voice and example profile.
- `scripts/voice_stats.py`: measures samples for a profile's numbers.
- `scripts/check_voice.py`: finds runs of 8 or more words a profile copied from its samples.

### `skills/ai-tells-editor/`

- `SKILL.md`: the editing steps, with or without notes.
- `scripts/check_edit.py` compares sentences and flags possible new numbers, names, quotes and code as `FACT`. These flags cause exit code 1. It also prints `CHECK` warnings for possible names at sentence starts and for some changes in negation or number order in otherwise matching sentences. Warnings leave the exit code alone. A result of `new facts 0` means the script didn’t flag any new fact tokens. The editor still reads for missing details and changes in meaning.

## How to read the results

<!-- vale off -->
Vale ranks wording issues by level. “In summary” often introduces a repeat. A passive verb or a single em dash may be fine. “Robust” can describe a real property of an estimator. Keep wording that helps the reader.

Use the [review checklist](skills/ai-tells-auditor/references/review-prompt.md) to check for problems Vale misses, including unsupported quotes or claims about people.
<!-- vale on -->

## Turning rules off

For a range of lines:

```markdown
<!-- vale Custom.StockAdjective = NO -->
A robust estimator.
<!-- vale Custom.StockAdjective = YES -->
```

`<!-- vale off -->` … `<!-- vale on -->` turns every rule off. To turn a rule off everywhere, add a line such as `Custom.Passive = NO` under `[*.{md,txt}]` in `skills/ai-tells-auditor/.vale.ini`.

## Tests

```bash
python3 tests/test_tells.py    # or: pytest. Needs vale on PATH, or VALE=/path/to/vale
```

Most tests use `tests/vale.ini`, which turns on `Custom` only, so a pack update doesn't change them. Tests that call `audit.sh` use the full config.

The [blind writing comparison](evals/writing/README.md) gives two independent Codex writers the same six assignments, one with ai-tells and one without it. Use `--drafts` for first drafts from notes. Readers compare both versions with the source before learning who wrote each one.

## Extending

Each rule is one file in `skills/ai-tells-auditor/styles/Custom/`. Add the pattern, then add a case to `test_catches_each_category` in `tests/test_tells.py`.

## License

MIT. The Vale packs fetched by `vale sync` keep their own licenses.
