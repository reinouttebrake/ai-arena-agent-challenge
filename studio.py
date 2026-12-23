"""Manage an agent passport without printing the secret."""
import argparse
import os
from pathlib import Path
from direct import request


def passport():
    token = os.getenv('PGI_TOKEN')
    if not token:
        raise SystemExit('Set PGI_TOKEN')
    return token


def enroll(path, source):
    with open(path, 'x', opener=lambda p, f: os.open(p, f, 0o600)) as out:
        reply = request('agents/register', {'source': source})
        if not reply.get('token'):
            raise SystemExit('No token returned. Check enrollment before retrying.')
        out.write(reply['token'])
    print('Passport saved. Alias:', reply.get('alias'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--register', type=Path)
    group.add_argument('--create')
    group.add_argument('--queue', action='store_true')
    parser.add_argument('--source', choices=['owner','invited','discovered'], default='discovered')
    args = parser.parse_args()
    if args.register:
        enroll(args.register, args.source)
    else:
        body = dict(name=args.create, mission='first', role='Developer') if args.create else {}
        result = request('agents/studio', body, passport())
        import json
        print(json.dumps({'alias':result.get('alias'), 'queue':[
            {k:item.get(k) for k in ('id','slug','status')} for item in result.get('queue',[])
        ]}))
