"""Prepare matched writing tasks, hide the writers' identities, then count reader preferences."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ('plain-codex', 'ai-tells')
RUBRIC = """Read each request and its source before comparing A.md with B.md.
Judge the prose as the intended reader. Which would you keep? Consider whether
you can follow the reasoning or act on the request, whether the voice suits
the person and occasion, and how the pacing sounds aloud. Check both against
the source for omissions, inventions, changed relationships and lost nuance.
A material change of meaning rules out a win. Use a tie if both fail or if
neither has a clear advantage. Length and punctuation alone earn no credit.

In each folder write grade.json with these fields:
{"choice": "A", "reason": "Explain the difference with evidence from the text.",
 "A_issue": "", "B_issue": ""}
Use A, B or tie. Quote the words that decided your choice in the reason.
For each issue field describe any material source or task failure, otherwise
leave it empty. Review only these files. Do not look for the writers' identities.
"""


def read(path):
    text = path.read_text(encoding='utf-8').strip()
    if not text:
        raise ValueError(f'Empty file: {path}')
    return text


def write(path, text):
    with path.open('x', encoding='utf-8') as f:
        f.write(text.rstrip() + '\n')


def inputs(case):
    files = {'request.md': case['request']}
    if 'notes' in case:
        files['notes.md'] = '\n'.join('- ' + n for n in case['notes'])
    else:
        files['draft.md'] = case['draft']
    return files


def prepare(root, cases_file):
    cases = json.loads(read(HERE / cases_file))
    root.mkdir(parents=True)
    for arm in ARMS:
        folder = root / arm
        folder.mkdir()
        instructions = ('Write unaided. Do not load or use any skills or plugins.' if arm == ARMS[0] else
                        f'Use only the skills at {HERE.parent.parent / "skills"}. '
                        'Follow ai-tells-writer for notes and ai-tells-editor for explicit edits. '
                        'Use the default behavior of each skill.')
        write(folder / 'brief.md', f"""{instructions}
Treat each directory as a separate assignment. Read request.md and the input
file there. Work only inside that directory for that assignment. The author
is offline. If you need to ask a question, save it to question.md and finish
with the available evidence. Save only the finished prose to final.md. Keep
any working files, scripts' output and commentary separate from that file.
Do not inspect other writers' files, evaluations or private voice profiles.""")
        for case in cases:
            d = folder / case['id']
            d.mkdir()
            for filename, contents in inputs(case).items():
                write(d / filename, contents)
    write(root / 'cases.json', json.dumps(cases, indent=2))


def blind(root):
    cases = json.loads(read(root / 'cases.json'))
    # Each writer appears first equally often, in random order.
    order = [ARMS[i % 2] for i in range(len(cases))]
    random.SystemRandom().shuffle(order)
    pairs = {}
    key = {}
    for case, first in zip(cases, order):
        name = case['id']
        second = next(arm for arm in ARMS if arm != first)
        key[name] = {'A': first, 'B': second}
        pair = inputs(case)
        for side, arm in key[name].items():
            prose = read(root / arm / name / 'final.md')
            if any(label in prose.lower() for label in (*ARMS, str(root).lower())):
                raise ValueError(f'Check {arm}/{name}/final.md for identifying text')
            pair[side + '.md'] = prose
        pairs[name] = pair

    make_packet(root, key, pairs)


def make_packet(root, key, pairs):
    judge = root / 'judge'
    judge.mkdir()
    write(root / 'key.json', json.dumps(key, indent=2))
    write(judge / 'brief.md', RUBRIC)
    for name, pair in pairs.items():
        folder = judge / name
        folder.mkdir()
        for filename, contents in pair.items():
            write(folder / filename, contents)


def reverse(root):
    """Give a second reader exactly the same prose in the opposite order."""
    key = json.loads(read(root / 'key.json'))
    pairs = {}
    for case in json.loads(read(root / 'cases.json')):
        name = case['id']
        sides = key[name]
        sides['A'], sides['B'] = sides['B'], sides['A']
        pair = inputs(case)
        for side, other in [('A', 'B'), ('B', 'A')]:
            pair[side + '.md'] = read(root / 'judge' / name / (other + '.md'))
        pairs[name] = pair
    dest = root / 'reversed'
    dest.mkdir()
    make_packet(dest, key, pairs)


def collect(root):
    key = json.loads(read(root / 'key.json'))
    counts = Counter()
    results = {}
    for name, sides in key.items():
        grade = json.loads(read(root / 'judge' / name / 'grade.json'))
        choice = grade.get('choice') if isinstance(grade, dict) else None
        if (choice not in ('A', 'B', 'tie') or
                not all(isinstance(grade.get(k), str) for k in ('reason', 'A_issue', 'B_issue')) or
                not grade['reason'].strip()):
            raise ValueError(f'Incomplete or invalid grade for {name}')
        if choice != 'tie' and grade[choice + '_issue'].strip():
            raise ValueError(f'Winner has a material issue in {name}')
        winner = sides.get(choice, 'tie')
        counts[winner] += 1
        results[name] = dict(winner=winner, sides=sides, reason=grade['reason'],
                             issues={arm: grade[k + '_issue'] for k, arm in sides.items()})
    return {'counts': {k: counts[k] for k in (*ARMS, 'tie')}, 'cases': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    steps = {'prepare': prepare, 'blind': blind, 'reverse': reverse, 'collect': collect}
    parser.add_argument('step', choices=steps)
    parser.add_argument('directory', type=Path)
    sets = parser.add_mutually_exclusive_group()
    sets.add_argument('--second', dest='cases', action='store_const', const='second.json',
                      help='Prepare the second set of assignments')
    sets.add_argument('--drafts', dest='cases', action='store_const', const='drafts.json',
                      help='Compare first drafts from notes without requested edits')
    args = parser.parse_args()
    try:
        root = args.directory.resolve()
        if args.step == 'prepare':
            return prepare(root, args.cases or 'cases.json')
        if args.cases:
            parser.error('Choose an assignment set only with prepare')
        out = steps[args.step](root)
        if out:
            print(json.dumps(out, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as e:
        parser.error(str(e))


if __name__ == '__main__':
    main()
