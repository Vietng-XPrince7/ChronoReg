import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from advisor_fact_application import route
from advisor_knowledge_use import scoped_options,curriculum_query
from advisor_grounded_answer import Evidence
from knowledge import Chunk

class FocusedCounsel(unittest.TestCase):
    def test_load_counsel(self):
        # Fixture has the required exact concepts, not a claim of live source review.
        texts={ (21,1):'Không bao gồm giáo dục thể chất, giáo dục quốc phòng - an ninh, kỹ năng bổ trợ, cải thiện điểm, tự chọn tự do. Tối thiểu 2/3, tối đa 3/2 tải chuẩn. Không tính học kỳ cuối.',
                (23,1):'Điểm trung bình chung học kỳ dưới 2,00 nhưng chưa thuộc diện bị buộc thôi học, sinh viên được đăng ký học không quá 18 tín chỉ trong mỗi học kỳ chính.'}
        def get(root,a,k):
            return dict(path='fixture.md',sha256='a'*64,source_url='https://example.test',answer=texts[a,k],articles=[{'article':a,'clause':k}])
        with patch('advisor_fact_application.get',side_effect=get):
            for g in ('dưới 2,0','thấp hơn 2.00','1,75'):
                q=f'K69 GPA học kỳ trước {g} thì nên đăng ký kỳ chính thế nào để cải thiện?'
                r,_=route(Path('.'),q,{})
                self.assertEqual(r['metadata']['advisor_intent'],'study_load_guidance');self.assertIn('Không cố đăng ký đủ 18',r['answer']);self.assertIn('GPA kỳ khác CPA',r['answer']);self.assertIn('Gợi ý của cố vấn',r['answer'])
            for q in ('K71 GPA kỳ trước dưới 2,0 thì nên đăng ký kỳ chính thế nào?', 'K69 GPA kỳ trước dưới 2,01 thì nên đăng ký kỳ chính thế nào?', 'K69 GPA kỳ trước không dưới 2,0 thì nên đăng ký kỳ chính thế nào?', 'K69 GPA kỳ trước 2,0 thì nên đăng ký kỳ chính thế nào?', 'K69 GPA kỳ trước dưới 2,0 thì nên đăng ký kỳ phụ thế nào?', 'K69 CPA dưới 2,0 thì nên đăng ký kỳ chính thế nào?', 'K69 GPA kỳ trước dưới 2,0 thì nên đăng ký kỳ chính thế nào theo QĐ 5115?'):
                self.assertIsNone(route(Path('.'),q,{}),q)
        with patch('advisor_fact_application.get',return_value=None):
            self.assertIsNone(route(Path('.'),'K69 GPA kỳ trước dưới 2,0 thì nên đăng ký kỳ chính thế nào?',{}))
    def test_hybrid_scope_and_relevance(self):
        def row(y,t):
            c=Chunk(f'data/raw/uet/curricula/ktmt-{y}.md','a'*64,t,'Kỹ thuật máy tính','archived_reference',(y,),cohort_from=y)
            return Evidence('Kỹ thuật máy tính '+str(y),t,c.path,c.sha,None,'archived_reference',chunk=c),t
        unrelated=row(2025,'Mã học phần: UET.CE3088; Học phần: Các vấn đề hiện đại của Kỹ thuật máy tính; Số tín chỉ: 2')
        relevant=row(2025,'Mã học phần: UET.CE3167; Học phần: Thiết kế hệ thống nhúng IoT và vi điều khiển; Số tín chỉ: 3')
        older=row(2022,'Hệ thống nhúng, IoT, vi điều khiển và thiết bị thông minh.')
        q='Em thích làm phần mềm cho thiết bị thông minh, nên học gì ở ngành Kỹ thuật máy tính UET?'
        self.assertIn('hệ thống nhúng',curriculum_query(q))
        with patch('advisor_grounded_answer.collect',return_value=[]),patch('advisor_evidence_select.candidates',return_value=[unrelated,older,relevant]),patch('advisor_grounded_answer.still_valid',return_value=True):
            d={};picked=scoped_options(SimpleNamespace(),q,d)
            self.assertTrue(picked);self.assertEqual(picked[0],relevant);self.assertNotIn(older,picked);self.assertEqual(d['advice_candidate_cohort'],2025)
    def test_standalone_year_clarification(self):
        import tempfile
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from conversation import add_conversation
        from test_quality_routes import Request
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='GREEN')))
            def dispatch(req):return {'answer':'original','routing':{'risk_tier':'GREEN'},'metadata':{}}
            add_conversation(s,dispatch,Request,root);c=TestClient(s.app)
            q='Thế năm học 2024-2025 thì sao?'
            r=c.post('/api/advisor/chat',json={'question':q,'experience':'advisor','force_engine':'auto'}).json();self.assertEqual(r['metadata']['advisor_intent'],'advisor_clarification');self.assertIsNone(r['context_token']);self.assertIn('thông tin nào',r['answer']);self.assertEqual(r['metadata']['interactive_model_calls'],0)
            r=c.post('/api/advisor/chat',json={'question':q,'experience':'advisor','force_engine':'lora'}).json();self.assertEqual(r['answer'],'original')
