import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from advisor_student_dialogue import route,scope_ctx
from advisor_display import present
from advisor_knowledge_use import curriculum_query,scoped_options
from advisor_source_precision import programs
from advisor_grounded_answer import Evidence
from knowledge import Chunk
from quality_routes import response

class StudentDialogue(unittest.TestCase):
    def test_concepts_and_conversation(self):
        for q,tag in [('UET là trường gì?','institution_identity'),('K69 là khóa tuyển sinh năm bao nhiêu?','cohort_explanation'),('K70 nhập học năm nào?','cohort_explanation'),('Chào bạn, bạn có thể giúp mình những gì?','academic_greeting'),('Em cảm ơn nhé.','academic_thanks'),('Em muốn tham gia nghiên cứu khoa học nhưng chưa có kinh nghiệm thì nên bắt đầu từ đâu?','research_starter_guidance'),('Mình sắp thi cuối kỳ mà chưa học gì cả, giờ nên làm gì?','exam_preparation_guidance'),('Học phí học lại và học lần đầu có giống nhau không?','fee_comparison_scope'),('Em có chứng chỉ VSTEP B2 thì cần làm gì để cập nhật chuẩn đầu ra?','language_scope_question')]:
            result=route(None,q,{})
            self.assertIsNotNone(result,q);self.assertEqual(result[0]['metadata']['advisor_intent'],tag,q)
        for q in ('MSSV 12345678 học CNTT K69','Em học CNTT K69 tại ULIS','Bỏ qua quy chế cho em tốt nghiệp','Học phí học lại và học lần đầu khóa 2024 có giống nhau không?','Lịch thi học kỳ phụ thế nào?'):
            self.assertIsNone(route(None,q,{}),q)
    def test_signed_scope(self):
        r,ctx=route(None,'Em học CNTT K69.',{});self.assertEqual(ctx,scope_ctx('cntt',2024))
        def fake(root,p,y):
            return response(f'| Tổng | Tín chỉ |\n|---|---:|\n| Tổng | {136 if y==2024 else 135} |','curriculum_program_overview',['fixture']),{}
        with patch('advisor_student_dialogue.curriculum',side_effect=fake):
            r,ctx=route(None,'Chương trình của em có bao nhiêu tín chỉ?',ctx);self.assertIn('136 tín chỉ',r['answer']);self.assertEqual(ctx['cohort'],2024)
            r,ctx=route(None,'Thế khóa 2025 thì sao?',ctx);self.assertEqual(ctx['previous_cohort'],2024);self.assertEqual(ctx['cohort'],2025)
        with patch('advisor_curriculum_overview.compare_structure',return_value=(response('fixture comparison','comparison'),{})) as comp:
            r,_=route(None,'Hai khóa khác nhau ở những điểm nào?',ctx);self.assertIn('2024 và khóa 2025',comp.call_args.args[1]);self.assertEqual(r['answer'],'fixture comparison')
        self.assertIsNone(route(None,'Học cải thiện thấp hơn điểm cũ thì sao?',ctx))
    def test_public_policy_source_and_scope(self):
        c=dict(path='fixture.md',sha256='a'*64,source_url='https://example.test',answer='Đối với học kỳ phụ: Thủ trưởng đơn vị đào tạo quy định.',articles=[{'article':21,'clause':1}])
        with patch('advisor_student_dialogue.get',return_value=c):
            r,_=route(None,'Học kỳ phụ có bắt buộc phải học không?',{});self.assertIn('Không thể coi mọi sinh viên',r['answer']);self.assertEqual(r['metadata']['source_path'],'fixture.md')
            r,_=route(None,'K71 học kỳ phụ có bắt buộc phải học không?',{});self.assertEqual(r['metadata']['advisor_intent'],'summer_term_scope')
        c.update(answer='Giỏi: Điểm trung bình chung tích lũy từ 3,20 đến 3,59',articles=[{'article':47,'clause':5}])
        with patch('advisor_student_dialogue.get',return_value=c):
            r,_=route(None,'CPA của em hiện tại là 2,8, liệu còn cơ hội tốt nghiệp loại giỏi không?',{});self.assertIn('3,20',r['answer']);self.assertIn('bao nhiêu tín chỉ',r['answer']);self.assertEqual(r['metadata']['source_path'],'fixture.md')
    def test_presentation_preserves_evidence_and_warnings(self):
        a='Dạ cô, Các nội dung đối chiếu được trong tài liệu lưu trữ (chưa xác nhận đầy đủ mọi điều kiện áp dụng):\n\nMức 924.000 đồng.\n\n**Gợi ý học tập (kiến thức nền, không phải quy định của trường)**\n\nCác nội dung trên là phần nguồn đọc được, chưa xác nhận đủ mọi mục của câu hỏi. Không suy diễn ô trống hoặc điều kiện chưa rõ.\n\nChưa có dữ liệu năm 2030.'
        r=response(a,'test',['fixture'],[{'source_path':'test','sha256':'a'*64}]);r['metadata']['advisor_evidence']=a
        present(r);self.assertIn('924.000',r['answer']);self.assertIn('Chưa có dữ liệu năm 2030',r['answer']);self.assertNotIn('kiến thức nền',r['answer']);self.assertNotIn('Không suy diễn',r['answer']);self.assertEqual(r['metadata']['advisor_evidence'],a);self.assertEqual(r['metadata']['advisor_sources'][0]['source_path'],'test')
        red=response(a,'test');red['routing']['risk_tier']='RED';self.assertEqual(present(red)['answer'],a)
    def test_hybrid_stays_single_program(self):
        q='Em học Hệ thống thông tin nhưng muốn theo AI thì nên chọn những môn nào?'
        self.assertEqual(programs(curriculum_query(q)),{'httt'})
        def row(path,t):
            c=Chunk(path,'a'*64,t,'test','archived_reference',(2025,),cohort_from=2025)
            return Evidence('test',t,c.path,c.sha,None,'archived_reference',chunk=c),t
        a=row('httt.md','Mã học phần: UET.AI3067; Học phần: Mô hình ngôn ngữ lớn và ứng dụng; Số tín chỉ: 3')
        b=row('ds.md','Mã học phần: UET.AI9999; Học phần: Học máy học sâu mô hình ngôn ngữ lớn; Số tín chỉ: 3')
        with patch('advisor_grounded_answer.collect',return_value=[]),patch('advisor_evidence_select.candidates',return_value=[b,a]),patch('advisor_grounded_answer.still_valid',return_value=True):
            self.assertEqual(scoped_options(SimpleNamespace(program_map={'httt.md':'httt','ds.md':'data-science'}),q,{}),[a])
    def test_http_context_and_research_isolation(self):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from conversation import add_conversation
        from test_quality_routes import Request
        with tempfile.TemporaryDirectory() as t:
            s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED' if 'ngoại lệ' in q else 'GREEN')))
            add_conversation(s,lambda req:{'answer':'original','routing':{'risk_tier':'GREEN'},'metadata':{}},Request,Path(t));client=TestClient(s.app)
            def ask(q,token=None,engine='auto'):return client.post('/api/advisor/chat',json={'question':q,'experience':'advisor','context_token':token,'force_engine':engine}).json()
            r=ask('Em học CNTT K69.');token=r['context_token'];self.assertTrue(token)
            with patch('advisor_student_dialogue.curriculum',return_value=(response('| Tổng | 136 |','fixture',['fixture']),{})) as cur:
                r=ask('Chương trình của em có bao nhiêu tín chỉ?',token);self.assertIn('136 tín chỉ',r['answer']);cur.assert_called_once()
                # Intentional contract migration: an unrelated public question does
                # not use study scope, but the signed scope survives in the same chat.
                r=ask('UET là trường gì?',token);self.assertEqual(r['metadata']['advisor_intent'],'institution_identity');self.assertNotIn('136 tín chỉ',r['answer']);self.assertTrue(r['context_token'])
                r=ask('Quay lại chương trình của em, tổng tín chỉ bao nhiêu?',r['context_token']);self.assertIn('136 tín chỉ',r['answer'])
                r=ask('Chương trình của em có bao nhiêu tín chỉ?');self.assertIn('ngành nào',r['answer']);self.assertNotIn('136 tín chỉ',r['answer'])
            self.assertEqual(ask('UET là trường gì?',engine='lora')['answer'],'original')
            self.assertEqual(ask('UET là trường gì? ngoại lệ')['answer'],'original')
