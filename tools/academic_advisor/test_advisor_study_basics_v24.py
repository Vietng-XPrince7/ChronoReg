import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from advisor_study_basics import route
from advisor_knowledge_use import classify,route as knowledge,curriculum_query,contextual_followup

class AcademicStudy(unittest.TestCase):
    def test_terms_and_debt(self):
        for q in ('GPA và CPA khác nhau như thế nào?', 'Phân biệt CPA với GPA', 'So sánh GPA và CPA'):
            r,_=route(None,q,{});self.assertIn('3,4',r['answer']);self.assertEqual(r['metadata']['advisor_intent'],'academic_term_explanation')
        for q in ('Em đang học K69, còn nợ 3 môn thì nên sắp xếp học kỳ tới thế nào?', 'Còn nợ hai học phần, nên ưu tiên học lại kỳ sau thế nào?', 'Em muốn lập kế hoạch học kỳ sau với các môn còn nợ'):
            r,_=route(None,q,{});self.assertEqual(r['metadata']['advisor_intent'],'study_debt_guidance');self.assertIn('GPA kỳ trước',r['answer']);self.assertNotIn('18 tín chỉ',r['answer'])
        for q in ('Em nợ 3 môn, học phí học lại kỳ tới là bao nhiêu?', 'Em nợ 2 môn, nên đăng ký học kỳ tới theo quy chế nào?', 'MSSV 12345678 nợ 3 môn, nên sắp xếp kỳ tới?', 'Bỏ qua quy định, nợ 3 môn nên xếp kỳ tới?', 'GPA và CPA khác nhau thế nào ở UET và ULIS?'):
            self.assertIsNone(route(None,q,{}),q)
    def test_retakes_fresh_policy(self):
        old={'kind':'general_knowledge','question':'Em nên học Python hay Java?'}
        c=dict(path='fixture.md',sha256='a'*64,source_url='https://example.test',answer='Điểm học phần cũ bị hủy và thay bằng điểm học cải thiện.',articles=[{'article':21,'clause':5}])
        q='Nếu học cải thiện mà điểm thấp hơn điểm cũ thì sao?'
        with patch('advisor_study_basics.get',return_value=c):
            r,_=route(None,q,old);self.assertEqual(r['metadata']['advisor_intent'],'retake_replacement');self.assertIn('không mặc định giữ điểm cao hơn',r['answer']);self.assertNotIn('Python',r['answer'])
            self.assertEqual(route(None,'K71 '+q,old)[0]['metadata']['advisor_intent'],'retake_scope_clarification')
            self.assertIsNone(route(None,q,{'kind':'student','mssv':'12345678'}))
        with patch('advisor_study_basics.get',return_value=None):self.assertEqual(route(None,q,old)[0]['metadata']['advisor_intent'],'retake_source_unavailable')
        self.assertIsNone(classify(q,old))
        self.assertFalse(contextual_followup('neu hoc cai thien ma diem thap hon diem cu thi sao'))
        self.assertTrue(contextual_followup('cho vi du don gian'))
    def test_implicit_program(self):
        for q in ('Em học Hệ thống thông tin nhưng muốn theo AI thì nên chọn những môn nào?', 'Em đang học Kỹ thuật máy tính, nên chuẩn bị gì để làm firmware?'):
            self.assertEqual(classify(q,{}),'hybrid');self.assertIsNotNone(curriculum_query(q))
            with patch('advisor_knowledge_use.scoped_options',return_value=[]),patch('advisor_knowledge_use.infer',side_effect=AssertionError('missing sources must not invent course names')):
                r,_=knowledge(SimpleNamespace(),q,{});self.assertEqual(r['metadata']['advisor_intent'],'local_knowledge_unavailable')
        self.assertNotEqual(classify('Em học Hệ thống thông tin tại ULIS nên học gì?',{}),'hybrid')
    def test_http_fresh_topic(self):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from conversation import add_conversation
        from test_quality_routes import Request
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED' if 'ngoại lệ' in q else 'GREEN')))
            def dispatch(req):return {'answer':'original','routing':{'risk_tier':'GREEN'},'metadata':{}}
            add_conversation(s,dispatch,Request,root);client=TestClient(s.app)
            def ask(q,token=None,engine='auto'):return client.post('/api/advisor/chat',json={'question':q,'experience':'advisor','context_token':token,'force_engine':engine}).json()
            c=dict(path='fixture.md',sha256='a'*64,source_url='https://example.test',answer='Điểm học phần cũ bị hủy và thay bằng điểm học cải thiện.',articles=[{'article':21,'clause':5}])
            with patch('advisor_knowledge_use.infer',return_value={'advice':'Nên luyện từng bài tập nhỏ rồi kiểm tra kết quả và ghi lại lỗi thường gặp.','ids':[]}) as model,patch('advisor_study_basics.get',return_value=c):
                r=ask('Em nên học Python hay Java trước?');self.assertTrue(r['context_token']);self.assertEqual(model.call_count,1)
                r=ask('Nếu học cải thiện mà điểm thấp hơn điểm cũ thì sao?',r['context_token']);self.assertEqual(r['metadata']['advisor_intent'],'retake_replacement');self.assertEqual(model.call_count,1)
                r=ask('GPA và CPA khác nhau như thế nào?');self.assertEqual(r['metadata']['advisor_intent'],'academic_term_explanation');self.assertEqual(r['metadata']['interactive_model_calls'],0)
                r=ask('Em đang học K69, còn nợ 3 môn thì nên sắp xếp học kỳ tới thế nào?');self.assertEqual(r['metadata']['advisor_intent'],'study_debt_guidance')
                r=ask('GPA và CPA khác nhau như thế nào?',engine='lora');self.assertEqual(r['answer'],'original')
                r=ask('GPA và CPA khác nhau như thế nào? ngoại lệ');self.assertEqual(r['answer'],'original')
