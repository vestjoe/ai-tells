# Blind writing comparison

Would a reader keep the piece Codex writes with ai-tells or the one it writes unaided? Each set uses six fictional assignments.

Choose a set when you run `prepare`. Use a fresh directory and report each set separately because the assignments differ.

| Option | What the writers do |
| --- | --- |
| Default | [Draft from notes and edit existing prose](cases.json) (four drafts, two edits) |
| `--second` | [A second set of drafting and editing assignments](second.json) |
| `--drafts` | [Draft from notes](drafts.json) without requesting a profile, review or edit |

## Write

Start from the repository root with Python 3. To compare drafting alone, use the following commands.

```sh
run=ai-tells-auditor-workspace/writing-1
python3 evals/writing/compare.py prepare "$run" --drafts
```

Give `plain-codex/brief.md` to one fresh Codex session and `ai-tells/brief.md` to another. Use the same model and settings. Give each writer its own directory. The second writer also needs access to the skills in this checkout. The brief tells the first writer to work without skills. Check the session logs for accidental use of an installed copy.

Each writer saves the finished prose in each assignment's `final.md`. The author is unavailable during this test. Writers can leave a question in `question.md` and finish from the notes. Review questions separately after judging.

## Read

```sh
python3 evals/writing/compare.py blind "$run"
python3 evals/writing/compare.py reverse "$run"  # optional second reader
```

Give a fresh reader just the `judge/` directory and ask them to follow its `brief.md`. For a second opinion, give a different reader just `reversed/judge/`. Keep the keys and working files private until both readers finish.

The first packet randomizes order and balances which writer appears first. The second reverses each pair. Both readers get the same request, original source and finished prose. They record a preference or tie, quote their evidence and flag any material change to the source or task. A piece with a material failure can't win.

## Compare

```sh
python3 evals/writing/compare.py collect "$run"
python3 evals/writing/compare.py collect "$run/reversed"  # if used
```

Compare decisions by assignment. Count each pair once. Report disagreements and ties alongside wins. If the readers disagree, look at the lines they quote. A small run can reveal a weak instruction, but it can’t establish a general win rate.

The commands only prepare files and collect judgments. You run the model sessions. The skills use their defaults. To compare revisions, hold the assignments, model and settings fixed and give the writers fresh sessions. Keep private voice samples outside the repository. Ask the author to judge work on fresh material.
