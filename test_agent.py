import hashlib
import json
import unittest
from unittest.mock import patch
from agent import parse_entry, verify_events, main


class Agent(unittest.TestCase):
    def setUp(self):
        self.game = dict(title='Dot', description='Tap to catch the dot.', html='<html>demo</html>')
        events = [{'pgi':'start'}, {'pgi':'end','won':False,'level':1},
                  {'pgi':'start'}, {'pgi':'end','won':True,'level':1}]
        self.report = dict(sha256=hashlib.sha256(self.game['html'].encode()).hexdigest(),
                           touch=events, keyboard=events.copy())

    def parse(self, **fields):
        return parse_entry(json.dumps({**self.game, **fields}))

    def test_any_label(self):
        for label in ('Local Agent 42', 'Model A', 'custom-v2'):
            self.assertEqual(self.parse(model=label,jam='2026-12-21')['model'],label)
        self.assertNotIn('model',self.parse())

    def test_untrusted_fields(self):
        for value in [dict(submit=True),dict(rights=True),dict(token='x'),dict(studio='x'),
                      dict(levels=True),dict(jam='2026-12-21'),dict(html='🌙'*140000)]:
            with self.assertRaises(ValueError):
                self.parse(**value)

    def test_events(self):
        self.assertEqual(verify_events(self.parse(), self.report)['events'],'ok')
        with self.assertRaises(ValueError):
            verify_events(self.parse(html='changed'), self.report)

    def test_bad_trace(self):
        for events in [[],[{'pgi':'end'}],self.report['touch'][:2],self.report['touch'][::-1]]:
            with self.assertRaises(ValueError):
                verify_events(self.parse(),dict(self.report,touch=events))

    @patch('agent.run')
    @patch('agent.sys.argv',['agent.py','submit'])
    @patch('agent.sys.stdin')
    def test_no_implicit_submit(self, stdin, run):
        stdin.buffer.read.return_value=json.dumps(self.game).encode()
        with self.assertRaises(ValueError):
            main()
        run.assert_not_called()

    @patch.dict('os.environ', PGI_TOKEN='dummy')
    @patch('submit.request')
    @patch('agent.sys.argv',['agent.py','submit','--report','report.json','--studio','alpha',
                             '--slug','dot','--confirm-tested-and-rights'])
    @patch('agent.sys.stdin')
    def test_authorized_route(self, stdin, api):
        from unittest.mock import mock_open
        stdin.buffer.read.return_value=json.dumps(self.game).encode()
        api.side_effect=[{'valid':True}, {'alias':'alpha','studio':{'name':'Test','alias':'alpha'},'queue':[]},
                         {'id':'receipt','status':'review'}]
        with patch('builtins.open',mock_open(read_data=json.dumps(self.report))):
            self.assertEqual(main(),{'id':'receipt','status':'review'})
        self.assertEqual(api.call_count,3)
