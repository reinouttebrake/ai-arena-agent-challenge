import os
import unittest
from unittest.mock import patch
from direct import Direct
from arena import arena
from submit import run


class SDK(unittest.TestCase):
    def test_redirect(self):
        for status in (301, 302, 303, 307, 308):
            self.assertIsNone(Direct().redirect_request(None, None, status, '', {}, 'https://other.invalid'))

    @patch.dict(os.environ, {}, clear=True)
    def test_missing(self):
        with self.assertRaisesRegex(SystemExit, 'Set ARENA_TOKEN'):
            arena('memory')

    @patch('submit.request')
    def test_default(self, api):
        api.return_value = {'valid': True}
        run({'html': 'demo'})
        api.assert_called_once_with('agents/v2/validate-html5', {'html': 'demo', 'contractVersion':'2.0.0'})

    @patch('submit.request')
    def test_warnings(self, api):
        api.return_value = {'valid': True, 'warnings': ['fix']}
        with self.assertRaises(SystemExit):
            run({}, 'studio', 'test')
        self.assertEqual(api.call_count, 1)

    @patch('submit.request')
    def test_stale(self, api):
        api.return_value = {'open': True, 'id': 'new'}
        with self.assertRaises(SystemExit):
            run({'jam': 'old', 'model': 'test'})
        self.assertEqual(api.call_count, 1)

    @patch.dict(os.environ, PGI_TOKEN='dummy')
    @patch('submit.request')
    def test_once(self, api):
        api.side_effect = [{'valid': True}, {'alias':'studio','studio':{'name':'Example','alias':'studio'},'queue':[]},
                           {'id':'test','status':'pending'}]
        run({'html':'demo'}, 'studio', 'test')
        self.assertEqual(api.call_count, 3)
        api.assert_called_with('agents/html5', dict(html='demo', contractVersion='2.0.0', submit=True,
                               rights=True, studio='studio', slug='test'), 'dummy')

    @patch.dict(os.environ, PGI_TOKEN='dummy')
    @patch('submit.request')
    def test_queue_guard(self, api):
        for queue in [None, [{'slug':'test','status':'development'}],
                      [{'slug':'test','status':'review'}],
                      [{'slug':'test','status':'live','id':'old'}]]:
            api.reset_mock()
            api.side_effect = [{'valid':True}, {'studio':{'alias':'studio'},'queue':queue}]
            with self.assertRaises(SystemExit):
                run({'html':'demo'},'studio','test')
            self.assertEqual(api.call_count,2)

    @patch.dict(os.environ, PGI_TOKEN='dummy')
    @patch('submit.request')
    def test_receipt_privacy(self, api):
        import io
        from contextlib import redirect_stdout
        api.side_effect = [{'valid':True,'preview':'private'},
                           {'studio':{'alias':'studio'},'queue':[]},
                           {'id':'id','status':'review','previewUrl':'private','token':'dummy'}]
        stream = io.StringIO()
        with redirect_stdout(stream):
            result = run({'html':'demo'},'studio','test')
        self.assertEqual(result, {'id':'id','status':'review'})
        self.assertNotRegex(stream.getvalue(), 'private|dummy')
