import unittest,copy,os
from unittest.mock import patch
from types import SimpleNamespace
from test_advisor_class_roster import fixture
from advisor_analysis_tool import route,validate
from advisor_grounded_answer import synthesis_model
from advisor_evidence_select import selection_model
from advisor_knowledge_use import advice_model
from local_slm import OLLAMA_TAG
from advisor_interactive_budget import interactive,limit_timeout,CURRENT

class Candidate2(unittest.TestCase):
    def setUp(self):self.r=fixture()
    def no_model(self,q):self.fail('unexpected model call: '+q)
    def test_model_roles(self):
        with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':'qwen3.5:4b-q4_K_M'}):
            self.assertEqual(advice_model(),'qwen3.5:4b-q4_K_M')
            self.assertEqual(synthesis_model(),OLLAMA_TAG)
            self.assertEqual(selection_model(),OLLAMA_TAG)
            @interactive
            def call(req):self.assertLessEqual(limit_timeout(90),25)
            call(SimpleNamespace(experience='advisor',force_engine='auto'))
    def test_ratio_and_count(self):
        for q in ('Tỷ lệ sinh viên nợ môn trong lớp?', 'Lớp mình có bao nhiêu bạn nợ học phần, tỷ lệ trên cả lớp?'):
            a,c=route(q,{},None,self.r,planner=self.no_model)
            self.assertIn('80%',a['answer']);self.assertIn('24/30',a['answer'])
            self.assertEqual(a['metadata']['roster_plan_source'],'direct_typed')
            b,cc=route('Đếm thôi, không cần tên',c,None,self.r,planner=self.no_model)
            self.assertIn('**24**',b['answer']);self.assertNotIn('24020002',b['answer'])
            self.assertEqual(cc['analysis_plan']['conditions'],c['analysis_plan']['conditions'])
            self.assertEqual(b['metadata']['roster_plan_source'],'signed_filter_followup')
            d,_=route('Cho xem tên',cc,None,self.r,planner=self.no_model)
            self.assertIn('24020002',d['answer'])
    def test_missing_threshold(self):
        a,_=route('Những bạn vừa GPA thấp vừa nợ môn',{},None,self.r,planner=self.no_model)
        self.assertIn('ngưỡng',a['answer']);self.assertNotIn('240200',a['answer']);self.assertIn('tín chỉ nợ',a['answer'])
    def test_missing_rows_and_immutable(self):
        self.r['students'][1]['owed_credits']=None;old=copy.deepcopy(self.r)
        a,_=route('Tỷ lệ sinh viên nợ môn trong lớp?',{},None,self.r,planner=self.no_model)
        self.assertIn('23/30',a['answer']);self.assertIn('tối thiểu',a['answer']);self.assertEqual(self.r,old)
    def test_scope_and_negative(self):
        for q in ('Tỷ lệ sinh viên nợ môn toàn trường?', 'Tỷ lệ nợ môn lớp khác?', 'GPA trung vị lớp K70', 'Bao nhiêu bạn nợ môn lớp A?', 'Tỷ lệ sinh viên không nợ môn trong lớp?'):
            self.assertIsNone(route(q,{},None,self.r,planner=lambda _:None))
        _,c=route('Tỷ lệ sinh viên nợ môn trong lớp?',{},None,self.r,planner=self.no_model)
        self.r['students'][0]['owed_credits']=3
        self.assertIsNone(route('Đếm thôi, không cần tên',c,None,self.r,planner=self.no_model))
    def test_no_context_leak(self):
        self.assertIsNone(route('Những bạn GPA thấp',{'kind':'student','mssv':'24020001'},None,self.r,planner=self.no_model))
