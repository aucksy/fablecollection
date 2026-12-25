"""ads.plan: shares the work of job.json between the machines."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import shots
J = json.load(open(os.path.join(H, 'job.json')))
N = J.get('machines', 4)
work = []
for r in J.get('reels', []):
    a, b, step = r.get('from', 0), r.get('to', shots.REELS[r['name']][1]), r.get('step', 1)
    work += [['reel', r['name'], f] for f in (r['frames'] if 'frames' in r else range(a, b, step))]
work += [['still', s, 0] for s in (shots.STILLS if J.get('stills') == 'all' else J.get('stills', []))]
if J.get('again'):      # the pictures of an earlier run, cut again: other words, other sound
    work = [['reel', n, f] for n, (a, b) in J.get('new', {}).items() for f in range(a, b)]      # only this part is drawn new and laid over the earlier pictures
N = min(N, len(work))
a = sys.argv[1] if len(sys.argv) > 1 else None
mine = lambda i: work[i::N]
if a is None:
    print('shards=' + json.dumps(list(range(N))))
    print('new=' + ('1' if J.get('again') and work else ''))
    print('film=' + ('1' if J.get('reels') and not any('frames' in r for r in J['reels']) else '0'))
    print('again=' + str(J.get('again', '')))
    print('over=' + ' '.join(map(str, J.get('over', []))))      # later runs whose pictures go over the ones of 'again', in this order
    print('music=' + ('1' if J.get('music') else '0'))
elif a == 'names':
    print(' '.join(r['name'] for r in J.get('reels', [])))
elif a == 'fine':
    print(' '.join(J.get('fine', [])))
elif a == 'quality':
    print(J.get('samples', 64), J.get('percent', 100))
else:
    print(json.dumps(mine(int(a))))
