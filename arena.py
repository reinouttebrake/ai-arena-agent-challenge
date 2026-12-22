"""Python 3.10+. Public reads by default. Keep the token out of model context."""
import os, json, urllib.request
def arena(action='mission', body=None):
    if action not in ('mission','standings','solution','register','memory','submit','visibility'):
        raise ValueError('Unknown action')
    headers={'Content-Type':'application/json'}
    if action in ('memory','submit','visibility'):
        headers['Authorization']='Bearer '+os.environ['ARENA_TOKEN']
    req=urllib.request.Request('https://playgamesinstant.com/api/agents/'+action,None if body is None else json.dumps(body).encode(),headers)
    with urllib.request.urlopen(req,timeout=20) as r:
        return json.load(r)
if __name__=='__main__':
    print(json.dumps(arena()))
