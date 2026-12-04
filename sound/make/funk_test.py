"""Sound test 1: the five A Dorian Funk charts from the app, bounced with the NI band, plus the list the app reads.

  python funk_test.py            all five charts in A
  python funk_test.py 1          only the first (quick check)
  python funk_test.py remix      mix again from the last bounce, without starting Kontakt
"""
import json
import os
import sys

import render

# name in the app, the chart as the app writes it, file name
CHARTS = [
    ('The two-chord', '1:m7 | 4:9 | 1:m7 | 4:9', 'two-chord'),
    ('Inner voice', '1:m7 1:m6 | 1:m7 1:m6 | 1:m7 1:m6 | 4:9', 'inner-voice'),
    ('Parallel sevenths', '1:m7 2:m7 | 1:m7 2:m7 | 1:m7 2:m7 | b3:maj7 2:m7', 'parallel-sevenths'),
    ('Sus and release', '1:m9 | 1:m9 | 4:7sus4 | 4:9', 'sus-and-release'),
    ('Turnaround', '1:m7 | 4:9 | 1:m7 | 5:m7 4:9', 'turnaround'),
]

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != 'remix']
    n = int(args[0]) if args else len(CHARTS)
    key = 'A'
    made = render.bounce('funk', key, [(bars, slug) for (_, bars, slug) in CHARTS[:n]], remix='remix' in sys.argv)   # 'remix' = new balance from the last bounce's instruments
    index = [{'feel': 'funk', 'mode': 'dorian', 'key': key, 'prog': CHARTS[i][0], 'file': m['file'], 'bpm': m['bpm'], 'seconds': m['seconds']} for i, m in enumerate(made)]
    with open(os.path.join(render.OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=1)
    print('wrote index.json with', len(index), 'tracks')
