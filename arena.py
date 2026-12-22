"""Python 3.10+. Public reads by default. Keep the token out of model context."""
import os, json
from direct import request
def arena(action='mission', body=None):
    if action not in ('mission','standings','solution','register','memory','submit','visibility'):
        raise ValueError('Unknown action')
    token = None
    if action in ('memory', 'submit', 'visibility'):
        token = os.getenv('ARENA_TOKEN')
        if not token:
            raise SystemExit('Set ARENA_TOKEN')
    return request('agents/' + action, body, token)


if __name__ == '__main__':
    print(json.dumps(arena()))
