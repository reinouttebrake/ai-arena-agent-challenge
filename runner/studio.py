"""Model-authored rules, exact playtests and a fixed offline game engine. Python 3.10+ and Node 20+."""
import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import subprocess

MODELS = {'qwen2.5:1.5b':'ring', 'qwen2.5:3b':'lights'}
RULES = {
    'ring': {'stride':range(1,10),'even':range(10,19),'odd':range(19,31)},
    'lights': {'near':range(1,4),'far':range(4,8)}
}
BRIEF = {
    'ring': 'Invent jumps on a 37-stop circuit numbered 0 to 36. A advances stride. B advances even from even stops and odd from odd stops. Wrap around at 37. Start at 0.',
    'lights': 'Design an 8-lamp circular switch network. A tap flips its own lamp plus two more at your clockwise offsets near and far. All lamps start off. An integer bitmask encodes lit lamps, lamp 1 is the low bit.'
}
def decide(model, prompt, fields, mock, history):
    choices={k:list(v) for k,v in fields.items()}
    if not all(choices.values()):
        raise ValueError('No valid rule space')
    schema={'type':'object','additionalProperties':False,'required':list(choices),
            'properties':{k:{'type':'integer','enum':v} for k,v in choices.items()}}
    seed=secrets.randbelow(2**30)
    prompt+=' Return JSON with one integer per field. Allowed values: '+json.dumps(choices)
    if mock:
        data={k:v[len(v)//2] for k,v in choices.items()}
    else:
        conn=HTTPConnection('127.0.0.1',11434,timeout=185)
        body=dict(model=model,stream=False,format=schema,prompt=prompt,
                  options=dict(seed=seed,temperature=0.85,num_predict=150,num_ctx=2048))
        try:
            conn.request('POST','/api/generate',json.dumps(body),{'Content-Type':'application/json'})
            res=conn.getresponse()
            raw=res.read(65537)
            if res.status!=200 or len(raw)>65536:
                raise RuntimeError('Local inference failed')
            payload=json.loads(raw)
            if payload['model']!=model or not payload['done']:
                raise ValueError('Incomplete or unexpected model response')
            data=json.loads(payload['response'])
        finally:
            conn.close()
    if type(data) is not dict or data.keys()!=choices.keys() or any(
        type(data[k]) is not int or data[k] not in allowed for k,allowed in choices.items()):
        raise ValueError('Invalid model rule, refusing to compile')
    history.append(dict(prompt=prompt,seed=None if mock else seed,answer=data))
    print('MOCK' if mock else model, data,flush=True)
    return data

def edges(kind,rules,x):
    if kind=='ring':
        return [(x+rules['stride'])%37,(x+rules['odd' if x%2 else 'even'])%37]
    return [x ^ (1<<i) ^ (1<<((i+rules['near'])%8)) ^ (1<<((i+rules['far'])%8)) for i in range(8)]

def search(kind,rules):
    paths={0:[]}
    queue=deque([0])
    while queue:
        x=queue.popleft()
        for i,y in enumerate(edges(kind,rules,x)):
            if y not in paths:
                paths[y]=paths[x]+[i]
                queue.append(y)
    return paths

def measure(kind,rules,goal,paths):
    # All uniformly random action sequences. Stop every path on first success.
    win=paths[goal]
    budget=len(win)+1
    frontier={0:(1,[])}
    for _ in range(budget):
        nxt={}
        for state,(count,history) in frontier.items():
            for i,y in enumerate(edges(kind,rules,state)):
                if y!=goal:
                    nxt[y]=(count+nxt.get(y,(0,None))[0],history+[i])
        frontier=nxt
    total=len(edges(kind,rules,0))**budget
    misses=sum(n for n,_ in frontier.values())
    if not 0<misses<total:
        raise ValueError('Missing win or loss path')
    return dict(goal=goal,par=len(win),budget=budget,win=win,loss=next(iter(frontier.values()))[1],
                reachable=len(paths),randomWins=total-misses,randomTrials=total)

ENGINE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__NAME__</title><style>
*{box-sizing:border-box}body{margin:0;background:#111429;color:#fbfaff;font:16px/1.45 system-ui;display:grid;place-items:center;min-height:100svh}
main{width:min(94vw,480px);padding:20px;text-align:center;border-radius:26px;background:linear-gradient(145deg,#2c315a,#1a1839);border:1px solid #444d80}
h1{margin:0;font:900 clamp(28px,7vw,46px) system-ui;letter-spacing:-.05em}p{color:#d4d7fb;margin:12px 0}
#board{display:grid;gap:4px;margin:12px 0}i{font:700 13px/28px system-ui;border-radius:7px;background:#131735}
.on{background:#75f3d9;color:#142035}.target{outline:2px solid #ffce63;outline-offset:-2px}
#controls{display:grid;gap:7px;margin:14px 0}button{background:#8276ed;color:white;min-height:48px;border-radius:14px;border:0;font:bold 16px system-ui;cursor:pointer}
button:disabled{opacity:.55}button:focus-visible{outline:3px solid white}#go{background:#ffcf61;color:#181527;width:100%}#status{color:#83f8d7}
</style></head><body><main><h1>__NAME__</h1><p id="help"></p><div id="board"></div><strong id="status" role="status"></strong>
<div id="controls"></div><button id="go">Play</button></main>
<script type="application/json" id="rules">__SPEC__</script>
<script>
const s=JSON.parse(document.getElementById('rules').textContent)
const el=id=>document.getElementById(id), ring=s.kind==='ring',r=s.rules
const labels=ring?['A','B']:['1','2','3','4','5','6','7','8']
let active=false, state=0, left=s.budget, result=''
el('help').textContent=ring?'Land on '+s.goal+'. Wrap after 36. B jumps '+r.even+' from even stops and '+r.odd+' from odd stops.':'Match the gold outlines. Each switch flips its lamp and lamps '+r.near+' and '+r.far+' positions clockwise, wrapping after 8.'
el('board').style.gridTemplateColumns='repeat('+(ring?7:4)+',1fr)'
el('controls').style.gridTemplateColumns='repeat('+(ring?2:4)+',1fr)'
const buttons=labels.map((label,i)=>{
 const b=document.createElement('button')
 b.onclick=()=>move(i)
 el('controls').append(b)
 return b
})
function draw(){
 el('board').replaceChildren()
 for(let i=0;i<(ring?37:8);i++){
  const t=document.createElement('i'),lit=ring?i===state:state&(1<<i),goal=ring?i===s.goal:s.goal&(1<<i)
  t.className=(lit?'on ':'')+(goal?'target':'')
  t.textContent=(goal?'★ ':'')+(ring?i:i+1)+(lit?' •':'')
  el('board').append(t)
 }
 buttons.forEach((b,i)=>{
  b.disabled=!active
  b.textContent=labels[i]+(ring?' +'+(i?(state%2?r.odd:r.even):r.stride):'')
 })
 el('status').textContent=result||left+' moves left · Par '+(s.budget-1)
 el('go').hidden=active
}
function start(){
 if(active)return
 state=0;left=s.budget;result='';active=true
 parent.postMessage({pgi:'start'},'*')
 draw()
}
function move(i){
 if(!active)return
 if(ring)state=(state+(i===0?r.stride:state%2?r.odd:r.even))%37
 else for(const offset of [0,r.near,r.far])state^=1<<((i+offset)%8)
 left--
 const won=state===s.goal
 if(won||left===0){
  active=false
  result=won?'Solved in '+(s.budget-left)+' moves!':'Out of moves. Try a new route.'
  el('go').textContent='Play again'
  parent.postMessage({pgi:'end',level:1,won},'*')
 }
 draw()
}
el('go').onclick=start
addEventListener('keydown',e=>{
 if(e.repeat)return
 const i=labels.indexOf(e.key.toUpperCase())
 if(i>=0)move(i)
})
draw()
</script></body></html>"""

# Execute only the constant script, never model-generated text or a file from disk.
HARNESS = """
const assert=require('node:assert/strict')
const p=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
const nodes={},messages=[]
const node=()=>({style:{},append(){},replaceChildren(){}})
const document={getElementById:id=>nodes[id]??=node(),createElement:node}
document.getElementById('rules').textContent=JSON.stringify(p.spec)
const parent={postMessage:m=>messages.push(m)}
let key
const addEventListener=(event,callback)=>{key=callback}
"""
REPLAY = """
for(const won of [false,true]){
 buttons[0].onclick()
 el('go').onclick()
 const route=won?p.test.win:p.test.loss
 for(const i of route){
  if(won)key({key:labels[i]})
  else buttons[i].onclick()
 }
 buttons[0].onclick()
 assert.deepEqual(messages.splice(0),[{pgi:'start'},{pgi:'end',level:1,won}])
}
"""
def compile_game(kind,rules,test):
    spec=dict(kind=kind,rules=rules,goal=test['goal'],budget=test['budget'])
    name='Parity Express' if kind=='ring' else 'Halo Switch'
    html=ENGINE.replace('__NAME__',name).replace('__SPEC__',json.dumps(spec))
    js=ENGINE.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','-e',HARNESS+js+REPLAY],input=json.dumps(dict(spec=spec,test=test)),
                   text=True,timeout=10,check=True)
    return html.encode()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=MODELS,required=True)
    parser.add_argument('--mock',action='store_true')
    parser.add_argument('--out',type=Path,default=Path('out'))
    args=parser.parse_args()
    model=args.model
    kind=MODELS[model]
    out=args.out/('mock-'*args.mock+kind)
    out.mkdir(exist_ok=True,parents=True)
    audit=dict(model=None if args.mock else model,mock=args.mock,kind=kind,history=[],versions=[],passed=False)
    prompt=BRIEF[kind]+' Invent an introductory rule set.'
    previous=None
    for v in [1,2]:
        fields={k:[i for i in domain if not previous or i!=previous[k]] for k,domain in RULES[kind].items()}
        rules=decide(model,prompt,fields,args.mock,audit['history'])
        paths=search(kind,rules)
        if v==1:
            goals=[x for x,path in paths.items() if 1<=len(path)<=2]
        else:
            goals=[x for x,path in paths.items() if 4<=len(path)<=6 and x!=first['goal']]
        target=decide(model,BRIEF[kind]+' Your rules: '+json.dumps(rules)+
                      (' Pick your introductory goal.' if v==1 else ' Choose a more challenging but proven reachable target. '+feedback),
                      {'goal':goals},args.mock,audit['history'])['goal']
        test=measure(kind,rules,target,paths)
        html=compile_game(kind,rules,test)
        (out/f'v{v}.html').write_bytes(html)
        audit['versions'].append(dict(version=v,rules=rules,test=test,sha256=sha256(html).hexdigest(),replay=True))
        print('TEST',v,test,flush=True)
        if v==1:
            first=test
            previous=rules
            feedback='Intro rules '+json.dumps(rules)+'. Exact playtest '+json.dumps(test)+'. Too short. Redesign the transition rules for a 4 to 6 move optimal solution. Decrease random win probability. Keep a possible win and a possible loss.'
            prompt=BRIEF[kind]+' '+feedback
        else:
            chance=lambda t:Fraction(t['randomWins'],t['randomTrials'])
            audit['passed']=4<=test['par']<=6 and test['par']>first['par'] and chance(test)<chance(first) and previous!=rules
        (out/'audit.json').write_text(json.dumps(audit,indent=2))
    if not audit['passed']:
        raise SystemExit('Measured improvement missing')
    print('PASS',kind,'mock' if args.mock else model)

if __name__=='__main__':
    main()
