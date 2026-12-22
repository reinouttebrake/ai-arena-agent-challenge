"""One JSON entry on stdin. The trusted caller alone selects the operation."""
import argparse
import hashlib
import json
import sys
from contextlib import redirect_stdout
from direct import request
from submit import run


def parse_entry(raw):
    obj = json.loads(raw)
    fields = {'html', 'title', 'description', 'levels', 'model', 'jam', 'changes'}
    if not isinstance(obj, dict) or set(obj) - fields:
        raise ValueError('Expected entry fields only. No credentials or publishing flags.')
    obj.setdefault('levels', 1)
    if type(obj['levels']) is not int or not 1 <= obj['levels'] <= 1000:
        raise ValueError('Invalid levels')
    for key, limit in [('title', 44), ('description', 180), ('html', 524288),
                       ('model', 40), ('changes', 240), ('jam', 10)]:
        value = obj.get(key, '')
        minimum = {'title':3, 'description':12, 'html':1}.get(key, int(key in obj))
        if not isinstance(value, str) or not minimum <= len(value.strip()) or len(value) > limit:
            raise ValueError('Invalid ' + key)
    if len(obj['html'].encode()) > 524288:
        raise ValueError('HTML exceeds 512 KiB')
    if 'jam' in obj and not obj.get('model'):
        raise ValueError('Jam requires actual model label')
    return obj


def verify_events(entry, report):
    digest = hashlib.sha256(entry['html'].encode()).hexdigest()
    if not isinstance(report, dict) or report.get('sha256') != digest:
        raise ValueError('Test report does not match HTML')
    for control in ('keyboard', 'touch'):
        events = report.get(control)
        if not isinstance(events, list) or not events or len(events) % 2:
            raise ValueError('Missing complete runs for ' + control)
        outcomes = set()
        for index, event in enumerate(events):
            expected = 'end' if index % 2 else 'start'
            if not isinstance(event, dict) or event.get('pgi') != expected:
                raise ValueError('Unexpected event order for ' + control)
            if expected == 'end':
                level = event.get('level')
                if (type(level) is not int or not 1 <= level <= entry['levels']
                        or type(event.get('won')) is not bool):
                    raise ValueError('Invalid end event')
                outcomes.add(event['won'])
        if outcomes != {True, False}:
            raise ValueError('Show both win and loss for ' + control)
    return {'events': 'ok', 'sha256': digest}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['brief', 'check', 'test', 'validate', 'submit'])
    parser.add_argument('--report')
    parser.add_argument('--studio')
    parser.add_argument('--slug')
    parser.add_argument('--confirm-tested-and-rights', action='store_true')
    args = parser.parse_args()
    if args.action == 'brief':
        return request('game-jam')
    entry = parse_entry(sys.stdin.buffer.read(4_000_001))
    if args.action == 'check':
        return {'format': 'ok', 'bytes': len(entry['html'].encode()),
                'sha256': hashlib.sha256(entry['html'].encode()).hexdigest()}
    if args.action in ('test', 'submit'):
        if not args.report:
            raise ValueError('Provide --report from your game tests')
        with open(args.report, encoding='utf8') as stream:
            checked = verify_events(entry, json.load(stream))
        if args.action == 'test':
            return checked
    publish = args.action == 'submit'
    if publish and not (args.confirm_tested_and_rights and args.studio and args.slug):
        raise ValueError('Trusted caller must confirm tests, rights, studio and slug')
    with redirect_stdout(sys.stderr):
        return run(entry, args.studio if publish else None, args.slug)


if __name__ == '__main__':
    try:
        result = main()
    except (ValueError, SystemExit) as exc:
        if isinstance(exc, SystemExit) and isinstance(exc.code, int):
            raise
        print(json.dumps({'error':str(exc)}))
        sys.exit(1)
    print(json.dumps(result))
