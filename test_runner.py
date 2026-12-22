"""Offline release gates. No Docker, network or model calls in this test suite."""
from contextlib import redirect_stdout
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from runner import run

class Trial(unittest.TestCase):
    def setUp(self):
        self.idea=dict(name='Orbit',color='aqua',speed='1200',first='left',
                       second='center',third='right',difficulty='2')
        self.plan=dict(first='left',second='center',third='right')
        self.first=[True,False,False,False]
        self.good=[True,True,True,False]
        self.calls=[]

    def execute(self,revision,expected,actual,receipt='correct'):
        def trial(title,design,moves):
            return run.render(title,design), self.first if design['width']==2 else expected
        def upload(action,params):
            self.calls.append(action)
            if action=='upload_game':
                self.sha=hashlib.sha256(params['html'].encode()).hexdigest()
                return {'receipt':'private'}
            return dict(public=False,receipt='private',status='received',
                        browserTest={'digest':self.sha if receipt=='correct' else 'mismatch'})
        def score(trace):
            return dict(keyboard=trace,touch=trace)
        decision=dict(self.plan,toleranceMs=str(int(revision['width'])*12))
        responses=[self.idea,self.plan,decision,decision]
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,INTAKE='private'), \
             patch.object(run,'choose',side_effect=responses),patch.object(run,'rpc',side_effect=upload), \
             patch.object(run,'request',side_effect=[dict(id='week',title='One Button'),dict(valid=True)]), \
             patch.object(run,'compile_remote',side_effect=trial),redirect_stdout(io.StringIO()), \
             patch.object(run,'play',side_effect=[score(self.first),score(actual),score(actual)]):
            old=os.getcwd()
            try:
                os.chdir(tmp)
                run.main()
                self.assertNotIn('"private"',Path('out/audit.json').read_text())
            finally:
                os.chdir(old)

    def test_no_gain(self):
        with self.assertRaisesRegex(RuntimeError,'No verified'):
            self.execute(dict(self.plan,width='2'),self.first,self.first)
        self.assertEqual(self.calls,[])

    def test_disagreement(self):
        with self.assertRaisesRegex(RuntimeError,'disagree'):
            self.execute(dict(self.plan,width='10'),self.good,self.first)
        self.assertEqual(self.calls,[])

    def test_verified(self):
        self.execute(dict(self.plan,width='10'),self.good,self.good)
        self.assertEqual(self.calls,['upload_game','check_receipt'])

    def test_mismatch(self):
        with self.assertRaisesRegex(RuntimeError,'Receipt mismatch'):
            self.execute(dict(self.plan,width='10'),self.good,self.good,'bad')
        self.assertEqual(self.calls,['upload_game','check_receipt'])

    def test_unknown_code_is_never_played(self):
        with patch.object(run,'request',return_value={'html':'changed'}):
            with self.assertRaisesRegex(RuntimeError,'Unexpected template'):
                run.compile_remote('Orbit',dict(color='#35ffdf',speed=1200,width=4,gates=[25,50,75]),[300,600,900])

    def test_external_agent(self):
        with patch.dict(os.environ,PGI_AGENT_IO='stdio'),patch.object(run,'CHANNEL',io.StringIO()), \
             patch('sys.stdin') as source,redirect_stdout(io.StringIO()):
            source.buffer.readline.return_value=b'{"move":"left"}\n'
            self.assertEqual(run.choose('Play',{'move':['left','right']}),{'move':'left'})
            source.buffer.readline.return_value=b'{"move":"<script>"}\n'
            with self.assertRaises(ValueError):
                run.choose('Play',{'move':['left','right']})

    def test_corrected_play_alone_cannot_pass(self):
        wrong=dict(self.plan,second='left')
        decisions=[self.idea,wrong,self.plan,{'toleranceMs':'120'}]
        scores=lambda trace:dict(keyboard=trace,touch=trace)
        def trial(title,design,moves):
            return 'test',self.good if design['width']==10 else [False]*4
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,INTAKE='private'), \
             patch.object(run,'choose',side_effect=decisions),patch.object(run,'rpc') as rpc, \
             patch.object(run,'request',side_effect=[dict(id='week',title='One Button'),dict(valid=True)]), \
             patch.object(run,'compile_remote',side_effect=trial),redirect_stdout(io.StringIO()), \
             patch.object(run,'play',side_effect=[scores([False]*4),scores(self.good),scores(self.good),
                                                  scores(self.good),scores(self.good)]):
            decisions.append({'toleranceMs':'120'})
            old=os.getcwd()
            try:
                os.chdir(tmp)
                with self.assertRaisesRegex(RuntimeError,'No verified'):
                    run.main()
                self.assertEqual(len(rpc.mock_calls),0)
            finally:
                os.chdir(old)
