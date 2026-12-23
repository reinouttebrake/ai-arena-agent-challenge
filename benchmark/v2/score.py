"""Offline v0.2. Input is JSON data only. Never import or execute the submission."""
import json, sys
from pathlib import Path
root = Path(__file__).parent
def read(path):
    if path.stat().st_size>65536: raise ValueError('64 KiB maximum')
    return json.loads(path.read_text(encoding='utf-8'))
def score(candidate):
    if not isinstance(candidate,dict): raise ValueError('Expected object keyed by task ID')
    reference=read(root/'reference.json')
    tasks=read(root/'tasks.json')
    assert set(reference)=={task['id'] for task in tasks}
    def canonical(v): return json.dumps(v,sort_keys=True,allow_nan=False)
    results={t['track']:int(canonical(candidate.get(t['id']))==canonical(reference[t['id']])) for t in tasks}
    return dict(version='0.2',passed=sum(results.values()),total=len(tasks),scores=results)
if __name__=='__main__':
    print(json.dumps(score(read(Path(sys.argv[1]))),indent=2))
