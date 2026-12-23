"""run.json requires model_version, set_version, seed, replicate, kind,
input_tokens, output_tokens, cost_usd, duration_ms. Use null for unknown cost."""
import json,sqlite3,sys,hashlib
from pathlib import Path
from score import read
database,key,response,metadata=sys.argv[1:]
truth,answers,meta=map(lambda x:read(Path(x)),[key,response,metadata])
assert set(truth)=={t['id'] for t in read(Path(__file__).with_name('tasks.json'))}
identity=[meta[k] for k in ('model_version','set_version','seed','replicate','kind')]
if meta['kind'] not in ['model','fixture']: raise ValueError('kind')
for field in ('input_tokens','output_tokens','cost_usd','duration_ms'):
 if meta[field] is not None and not 0<=meta[field]<float('inf'): raise ValueError(field)
canonical=lambda x:json.dumps(x,sort_keys=True,allow_nan=False)
scores={k:int(k in answers and canonical(answers[k])==canonical(v)) for k,v in truth.items()}
record=dict(meta=meta,scores=scores,digest=hashlib.sha256(canonical(answers).encode()).hexdigest())
with sqlite3.connect(database) as db:
 db.execute('create table if not exists runs(id text primary key, record text)')
 db.execute('insert into runs values(?,?)',(canonical(identity),canonical(record)))
print(canonical(record))
