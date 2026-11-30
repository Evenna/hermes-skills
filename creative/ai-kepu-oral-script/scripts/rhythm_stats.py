#!/usr/bin/env python3
"""Rhythm statistics for a reference video transcript and for the user's script library.

Usage:
  python3 rhythm_stats.py en <transcript.json>
  python3 rhythm_stats.py zh <workspace.json>

STATUS: UNTESTED. This file was written after the session of 2026-11-25 from a summary
of what was measured. It is not the code that produced the numbers in
references/benchmark-video-teardown.md, and it has never been run. Expect to fix it on
first use, and do not expect it to reproduce those numbers exactly.

Known guesses:
  - Transcript shape. The session's transcript had segments with word-level timestamps,
    but its key names were not recorded. This script accepts words keyed "s"/"e" or
    "start"/"end", and takes the duration from a top-level "duration" key or, failing
    that, from the last word's end time. Adjust if your file differs.
  - FILLERS. The session counted 8 filler words; only 就是, 这个 and 然后 were recorded
    by name. The other five below are a guess.
  - GREETING. The exact pattern used in the session was not recorded.

The zh mode reads the JSON from https://superfans.mantai.me/api/workspace:
"documents" (id, title, script, publishedScript, publishedAt) and
"metrics" (documentId, recordedAt, likes).
"""
import collections
import json
import re
import statistics as st
import sys

GREETING = r'\s*(哈喽|Hello|hello|HELLO|大家好)'
FILLERS = ['就是', '这个', '然后', '其实', '的话', '那个', '非常', '各种各样']
CONNECTORS = ['然后', '但', '所以']


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def word_times(w):
    start = w['s'] if 's' in w else w['start']
    end = w['e'] if 'e' in w else w['end']
    return start, end


def en(path):
    d = json.load(open(path))
    words = [word_times(w) for s in d['segments'] for w in s['words']]
    n = len(words)
    dur = d.get('duration') or words[-1][1]
    print('words', n, 'duration_s', round(dur), 'overall wpm', round(n / dur * 60))

    print('words per minute-bucket (the last bucket is partial):')
    for m in range(int(dur // 60) + 1):
        c = sum(1 for s, _ in words if m * 60 <= s < (m + 1) * 60)
        print(f'  min{m}: {c}')

    gaps = [(words[i + 1][0] - words[i][1], words[i][1]) for i in range(n - 1)]
    over = [g for g, _ in gaps if g > 0.5]
    print('gaps > 0.5s:', len(over))
    print('longest gaps:', [(round(g, 1), mmss(t)) for g, t in sorted(gaps, reverse=True)[:10]])

    text = ' '.join(s['text'] for s in d['segments'])
    sents = [x.strip() for x in re.split(r'(?<=[.?!])\s+', text) if x.strip()]
    lens = [len(x.split()) for x in sents]
    print('sentences', len(sents), 'median words', st.median(lens),
          'sentences of <=6 words', sum(1 for l in lens if l <= 6))
    questions = [x for x in sents if x.endswith('?')]
    print('questions', len(questions), '(includes interview and clip questions in the audio)')
    print('SHORT SENTENCES (<=6 words):', [x for x in sents if len(x.split()) <= 6])
    print('QUESTIONS:', questions)


def zh(path):
    d = json.load(open(path))
    docs = d['documents']
    by_doc = collections.defaultdict(list)
    for x in d['metrics']:
        by_doc[x['documentId']].append(x)
    latest = {k: sorted(v, key=lambda x: x['recordedAt'])[-1] for k, v in by_doc.items()}

    pub = [(i, x) for i, x in enumerate(docs) if len(x.get('publishedScript') or '') > 500]
    print('published scripts with >500 chars:', len(pub), 'of', len(docs), 'documents')

    def nchars(t):
        return len(re.sub(r'\s', '', t)) or 1

    total = ''.join(x['publishedScript'] for _, x in pub)
    n = nchars(total)
    print('per 1000 chars across all published scripts:')
    for f in FILLERS:
        print(f'  filler {f}: {round(total.count(f) / n * 1000, 1)}')
    share = sum(len(f) * total.count(f) for f in FILLERS) / n * 100
    print(f'  filler share of characters: {round(share, 1)}% (upper bound; includes normal uses)')
    for k in CONNECTORS:
        print(f'  connector {k}: {round(total.count(k) / n * 1000, 1)}')

    greet = [i for i, x in pub if re.match(GREETING, x['publishedScript'])]
    print('published scripts opening with a greeting:', len(greet), greet)

    ratios = []
    for i, x in pub:
        working = x.get('script') or ''
        if working.strip():
            ratios.append(nchars(x['publishedScript']) / nchars(working))
    if ratios:
        print('published/working length ratio: n', len(ratios), 'median', round(st.median(ratios), 2))

    cta = sum(1 for _, x in pub if re.search('关注|投稿|拜拜', x['publishedScript'][-260:]))
    print('endings with 关注/投稿/拜拜 in the last 260 chars:', cta, 'of', len(pub))

    with_g, without_g = [], []
    by_month = collections.defaultdict(list)
    for i, x in pub:
        b = latest.get(x['id'])
        if not b:
            continue
        by_month[(x.get('publishedAt') or '')[:7]].append(b['likes'])
        (with_g if re.match(GREETING, x['publishedScript']) else without_g).append(b['likes'])
    if with_g:
        print('likes, greeting opening: n', len(with_g), 'median', st.median(with_g))
    if without_g:
        print('likes, no greeting: n', len(without_g), 'median', st.median(without_g))
    print('likes by publish month as (n, median); read the greeting split against this:',
          {k: (len(v), st.median(v)) for k, v in sorted(by_month.items())})


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('en', 'zh'):
        sys.exit(__doc__)
    (en if sys.argv[1] == 'en' else zh)(sys.argv[2])
