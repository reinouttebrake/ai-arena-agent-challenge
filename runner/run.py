"""Model-directed one-button trials. Only the trusted template reaches Chromium."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from direct import request, Direct

MODEL=os.environ.get('MODEL','qwen2.5:0.5b')
GATES={'left':25,'center':50,'right':75}
OFFSETS=[0,-100,100,-350]
COLORS={'aqua':'#35ffdf','honey':'#ffd45b','rose':'#ff699f'}
def choose(prompt,options):
    schema={'type':'object','required':list(options),'additionalProperties':False,
            'properties':{k:{'type':'string','enum':v} for k,v in options.items()}}
    data=dict(model=MODEL,stream=False,format=schema,options=dict(temperature=0,num_predict=180,num_ctx=2048),
              prompt=prompt+' Return JSON. Choose one answer per key: '+json.dumps(options))
    req=urllib.request.Request('http://127.0.0.1:11434/api/generate',json.dumps(data).encode(),{'Content-Type':'application/json'})
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),Direct)
    with opener.open(req,timeout=140) as response:
        payload=json.load(response)
    answer=json.loads(payload['response'])
    if set(answer)!=set(options) or any(answer[k] not in choices for k,choices in options.items()):
        raise ValueError('Model returned an invalid choice')
    print('MODEL',MODEL,answer,flush=True)
    return answer

def render(title,design):
    return (ROOT/'game.html').read_text().replace('__TITLE__',title).replace('__DESIGN__',json.dumps(design,separators=(',',':')))

def play(html,moves):
    name='pgi-'+os.urandom(8).hex()
    cmd=['docker','run','--rm','--name',name,'--network=none','--read-only','--cap-drop=ALL',
         '--security-opt=no-new-privileges','--memory=1g','--cpus=2','--pids-limit=180',
         '--tmpfs','/tmp:rw,nosuid,nodev,size=256m','--shm-size=256m','-e','HOME=/tmp','-i','pgi-browser']
    try:
        proc=subprocess.run(cmd,input=json.dumps(dict(html=html,moves=moves,offsets=OFFSETS)),
                            text=True,stdout=subprocess.PIPE,timeout=70,check=True)
    finally:
        subprocess.run(['docker','rm','-f',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
    result=json.loads(proc.stdout)
    print('PLAY',result,flush=True)
    return result

def rpc(name,args):
    result=request('game-upload/mcp',{'jsonrpc':'2.0','id':1,'method':'tools/call',
                                    'params':{'name':name,'arguments':args}})['result']
    if result.get('isError'):raise RuntimeError('Private intake failed. Check before retry.')
    return json.loads(result['content'][0]['text'])

def compile_remote(title,design,moves):
    spec=dict(title=title,gates=design['gates'],moves=moves,speed=design['speed'],
              color=next(k for k,v in COLORS.items() if v==design['color']),width=design['width'])
    response=request('agent-trial',spec)
    # The server may not substitute a different script into the runner.
    expected=render(title,design)
    if response['html'] != expected or response['sha256'] != hashlib.sha256(expected.encode()).hexdigest():
        raise RuntimeError('Unexpected template. Refusing execution.')
    return expected,[row['won'] for row in response['trials']]


def main():
    if not re.fullmatch('[a-zA-Z0-9_.:-]{1,32}',MODEL):raise ValueError('Invalid model tag')
    brief=request('game-jam')
    print('BRIEF',brief['id'],brief['title'],flush=True)
    # Private trials are independent of weekly entry eligibility.
    idea=choose('Design a three-gate timing game. Pick a name, color, speed and three target positions.',
        {'name':['Orbit','Prism','Comet','Echo'],'color':list(COLORS),'speed':['1200','1600'],
         'first':list(GATES),'second':list(GATES),'third':list(GATES),'difficulty':['2','3']})
    title=idea['name']+' '+idea['color'].title()+' '+re.sub(r'[^A-Za-z0-9]', '', MODEL.split(':')[0]).title()[:26]
    keys=['first','second','third']
    targets=[idea[k] for k in keys]
    design=dict(color=COLORS[idea['color']],speed=int(idea['speed']),width=int(idea['difficulty']),
                gates=[GATES[key] for key in targets])
    original=design.copy()
    plan=choose('Play. Match each target exactly, in order. Targets: '+json.dumps(dict(zip(keys,targets))),
                {k:list(GATES) for k in keys})
    def actions(p):return [design['speed']*GATES[p[k]]//100 for k in keys]
    first,predicted=compile_remote(title,original,actions(plan))
    before=play(first,actions(plan))
    if any(v!=predicted for v in before.values()):
        raise RuntimeError('Initial browser and simulation disagree')
    history=[]
    best=None
    for attempt in range(2):
        revision=choose('You are a game designer. Aim to win on time and at 100ms early and late, but lose at 350ms early. '
            'You can narrow, preserve or widen the timing window. Width is tolerance in percent of speed. '
            'Pick the width and moves yourself. Original design: '+json.dumps(idea)+
            '. Targets to match: '+json.dumps(dict(zip(keys,targets)))+
            '. Your moves: '+json.dumps(plan)+'. Keyboard and touch results at offsets 0,-100,100,-350: '+
            json.dumps(before)+'. Earlier revisions and results: '+json.dumps(history),
            {'width':['1','2','3','4','6','8','10','12','15','18'],**{k:list(GATES) for k in keys}})
        design['width']=int(revision['width'])
        final,predicted=compile_remote(title,design,actions(revision))
        after=play(final,actions(revision))
        if any(v!=predicted for v in after.values()):
            raise RuntimeError('Browser and simulation disagree')
        history.append(dict(revision=revision,results=after))
        if all(after[k]==[True,True,True,False] for k in ['touch','keyboard']):
            # Replay the final strategy on the old build to separate design from player changes.
            baseline=before if actions(plan)==actions(revision) else play(first,actions(revision))
            if all(sum(baseline[k])<3 for k in ['touch','keyboard']):
                best=revision
                break
    if not best:
        raise RuntimeError('No verified design improvement. No submission.')
    print('CONTROLLED BASELINE',baseline,flush=True)
    entry=dict(html=final,title=title,levels=1,model=MODEL,
               description='Tap or press Space when the light reaches each of three gates.')
    valid=request('agents/html5',dict(entry,submit=False))
    if valid.get('valid') is not True or valid.get('warnings'):raise RuntimeError('Validation failed')
    digest=hashlib.sha256(final.encode()).hexdigest()
    print('VALIDATED',title,digest,flush=True)
    Path('out').mkdir(exist_ok=True)
    Path('out/game.html').write_text(final)
    audit=dict(title=title,model=MODEL,sha256=digest,before=before,after=after,design=design,
               initial=idea,plan=plan,revision=revision,history=history,baseline=baseline,offsets=OFFSETS)
    if os.getenv('INTAKE')=='private':
        receipt=rpc('upload_game',{k:v for k,v in entry.items() if k!='description'})
        key=receipt['receipt']
        check=rpc('check_receipt',{'receipt':key})
        if check['receipt']!=key or check['browserTest']['digest']!=digest or check['public'] is not False:
            raise RuntimeError('Receipt mismatch')
        audit.update(receiptFingerprint=hashlib.sha256(key.encode()).hexdigest(),status=check['status'])
        print('VERIFIED PRIVATE RECEIPT',audit['receiptFingerprint'],check['status'])
    Path('out/audit.json').write_text(json.dumps(audit,indent=2))

if __name__=='__main__':main()
