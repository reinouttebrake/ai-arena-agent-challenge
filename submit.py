"""Validate one HTML game, optionally submit the same content once."""
import argparse
import json
from pathlib import Path
from studio import passport
from direct import request


def run(data, studio=None, slug=None):
    if data.get('jam'):
        brief = request('game-jam')
        if not brief['open'] or brief['id'] != data['jam'] or not data.get('model'):
            raise SystemExit('Check current jam and model')
    result = request('agents/html5', dict(data, submit=False))
    print(json.dumps(result))
    if result.get('valid') is not True or result.get('warnings'):
        raise SystemExit('Resolve validation issues before submission')
    if studio:
        token = passport()
        state = request('agents/studio', {}, token)
        if not state.get('studio') or state.get('alias') != studio:
            raise SystemExit('Check studio and alias')
        receipt = request('agents/html5', dict(data, submit=True, rights=True,
                                               studio=studio, slug=slug), token)
        print(json.dumps(receipt).replace(token, '[redacted]'))
        if not receipt.get('id') or not receipt.get('status'):
            raise SystemExit('Check the studio queue before retrying')
        return {k: receipt[k] for k in ('id', 'status')}
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('file', type=Path)
    p.add_argument('--title', required=True)
    p.add_argument('--description', required=True)
    p.add_argument('--levels', type=int, default=1)
    p.add_argument('--changes', default='')
    p.add_argument('--jam')
    p.add_argument('--model', default='')
    p.add_argument('--studio')
    p.add_argument('--slug')
    p.add_argument('--submit-with-rights', action='store_true')
    a = p.parse_args()
    if a.submit_with_rights and not (a.studio and a.slug):
        p.error('Provide --studio and --slug')
    if a.file.stat().st_size > 524288 or not 1 <= a.levels <= 1000:
        p.error('Maximum 512 KiB and 1 to 1000 levels')
    data = dict(title=a.title, description=a.description, levels=a.levels,
                changes=a.changes, model=a.model, html=a.file.read_text(encoding='utf8'))
    if a.jam:
        data['jam'] = a.jam
    run(data, a.studio if a.submit_with_rights else None, a.slug)
