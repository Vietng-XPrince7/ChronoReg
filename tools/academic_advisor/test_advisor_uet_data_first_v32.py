"""Archive-backed integration checks; missing source evidence is never treated as PASS."""
import os,unittest,json
from pathlib import Path
from unittest.mock import patch
from advisor_uet_fast import route
from advisor_display import present
from whatif import simulate
from advisor_student_dialogue import valid_scope
from test_advisor_uet_final_v312 import PublicFinal

ROOT=Path(os.environ.get('CHRONOREG_TEST_REPO',Path(__file__).resolve().parents[2]))
class UETDataFirst(unittest.TestCase):
 def check(self,q,expected,prior=None):
  r=route(ROOT,q,prior or {});self.assertIsNotNone(r,q);a=present(r[0])['answer'];self.assertIn(expected,a,q);self.assertNotIn('Dạ cô',a);return r[1]
 def test_ielts_variants(self):
  for v,e in [('6.5','9,0'),('7.0','9,5')]:
   with self.subTest(v=v):self.check(f'IELTS {v} xét tuyển UET 2026 được lợi gì?',e)
 def test_compound_fee(self):
  for q,e in [('Mình học chương trình chuẩn K69, năm học 2026–2027 phải học lại một môn 3 tín chỉ và một môn 4 tín chỉ. Tổng cộng mất bao nhiêu tiền?','6.818.000'),('Ngành CNTT K69, học lại 2 và 3 TC trong CTĐT chuẩn năm học 2026–2027 tổng hết bao nhiêu?','4.870.000')]:
   with self.subTest(q=q):self.check(q,e)
 def test_name_reverse_unknown(self):
  self.check('Môn Cấu trúc dữ liệu và giải thuật của CNTT K69 có mã học phần là gì?','INT2210')
  self.check('CNTT K69 UET.FAKE9999 có phải môn bắt buộc không?','Chưa tìm thấy')
 def test_admission(self):
  self.check('Ngành Công nghệ thông tin năm 2025 lấy bao nhiêu điểm?','28,19')
  self.check('UET có ngành Kỹ thuật hạt nhân khóa 2025 không?','Không tìm thấy')
 def test_scholarship(self):
  self.check('Nếu GPA học kỳ đạt 3.8 nhưng điểm rèn luyện chỉ đạt loại khá thì có được học bổng không?','mức xét tối đa là khá')
  self.assertIsNone(route(ROOT,'Theo QĐ 4618, học bổng xét theo GPA hay CPA?',{}))
 def test_scope(self):
  c=self.check('Mình là sinh viên ngành Công nghệ thông tin K69.','QH-2024')
  c=self.check('Thế mình cần tích lũy bao nhiêu tín chỉ?','136',c)
  c=self.check('Nếu mình học xong 90 tín chỉ rồi thì còn bao nhiêu nữa?','46 tín chỉ',c)
  c=self.check('Nếu chuyển sang xem chương trình của K70 thì sao?','135',c)
  self.check('Quay lại ngành và khóa ban đầu của mình nhé, khóa luận tốt nghiệp bao nhiêu tín chỉ?','7 tín chỉ',c)
 def test_cpa(self):
  self.assertEqual(simulate('Mình học CNTT K69, CPA hiện tại 3.1 với 80 tín chỉ tính điểm. Nếu học thêm 20 tín chỉ và đạt GPA 3.6 thì CPA mới là bao nhiêu?')['projected_cpa'],'3.2')
  self.assertIn('4,70',simulate('Mình có CPA 2.9 với 100 tín chỉ tính điểm, chỉ còn 20 tín chỉ mới. Liệu có thể nâng CPA lên 3.2 không nếu điểm tối đa là 4?')['answer'])
 def test_hold(self):
  with patch('advisor_public_sections.fresh_ledger',create=True):
   with patch('advisor_evidence.fresh_ledger',return_value=[{'doc_id':'thong tin tuyen sinh 2026'}]):
    self.assertIsNone(route(ROOT,'IELTS 6.5 xét tuyển UET 2026 được lợi gì?',{}))
 def test_privacy(self):
  self.assertIsNone(route(ROOT,'CNTT K69 tổng bn tc, MSSV 12345678',{}))
  self.assertIsNone(route(ROOT,'CNTT K69 tổng bn tc',{'kind':'student'}))
 def test_stream_scope(self):
  # Same HTTP streaming implementation, no model or private roster.
  h=PublicFinal();h.root=ROOT;cl=h.client();token=None
  for q,e in [('Mình là sinh viên ngành Công nghệ thông tin K69.','QH-2024'),('Thế mình cần tích lũy bao nhiêu tín chỉ?','136'),('Nếu mình học xong 90 tín chỉ rồi thì còn bao nhiêu nữa?','46 tín chỉ'),('Nếu chuyển sang xem chương trình của K70 thì sao?','135'),('Quay lại ngành và khóa ban đầu của mình nhé, khóa luận tốt nghiệp bao nhiêu tín chỉ?','7 tín chỉ')]:
   d=h.ask(cl,q,token);self.assertIn(e,d['answer']);token=d.get('context_token');self.assertTrue(token)
  self.assertEqual(h.ask(cl,'CNTT K69 tổng bn tc',engine='lora')['answer'],'original')
class ReviewedPriority(unittest.TestCase):
 def setUp(self):
  # Exercise the actual reviewed-source fixture and HTTP endpoint. Force a
  # weaker archive selection to be available even without a local model.
  from test_advisor_evidence_173 import EvidenceTests
  from types import SimpleNamespace
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation
  from stream_chat import install_stream
  from test_quality_routes import Request
  from quality_routes import response
  self.f=EvidenceTests();self.f.setUp();self.addCleanup(self.f.tearDown)
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='GREEN')),_advisor_evidence_index=self.f.index,_semantic_pilot=True)
  add_conversation(s,lambda req:{'answer':'legacy','routing':{'risk_tier':'GREEN'},'metadata':{'engine_mode':'KNOWLEDGE_EXCERPTS'}},Request,self.f.root)
  install_stream(s.app,next(r.endpoint for r in s.app.routes if r.path=='/api/advisor/chat'),interval=0);self.cl=TestClient(s.app)
  def weak(library,q,prior,diagnostics=None):
   diagnostics.update(outcome='selected_reference_partial',reference_kind='selected_reference')
   r=response('Đoạn lưu trữ không trả lời yêu cầu.','structured_public_reference');r['metadata'].update(engine_mode='ADVISOR_EVIDENCE',inference_source='deterministic_structured_reference',reference_only=True)
   return r,{}
  m=patch('advisor_grounded_answer.route',side_effect=weak);self.weak=m.start();self.addCleanup(m.stop)
  from advisor_evidence import retrieve
  m=patch('advisor_evidence.retrieve',wraps=lambda q,i,enabled:retrieve(q,i,enabled,lambda q,ps:ps[0]));self.review=m.start();self.addCleanup(m.stop)
 def ask(self,q):
  r=self.cl.post('/api/advisor/chat/stream',json={'question':q,'experience':'advisor'});self.assertEqual(r.status_code,200)
  e=[json.loads(x) for x in r.text.splitlines()];d=e[-1]['data'];self.assertEqual(''.join(x['text'] for x in e if x['event']=='delta'),d['answer']);return d
 def test_reviewed_beats_available_weak_reference(self):
  d=self.ask(self.f.q);self.assertIn('14 ngày',d['answer']);self.assertEqual(d['metadata']['sha256'],self.f.sha);self.assertEqual(d['metadata']['advisor_intent'],'public_evidence');self.weak.assert_not_called()
 def test_hold_cannot_be_bypassed(self):
  self.f.hold.write_text(json.dumps({'doc_id':'g','content_sha256':self.f.sha}));d=self.ask(self.f.q);self.assertNotIn('14 ngày',d['answer']);self.assertNotIn('Đoạn lưu trữ không trả lời',d['answer']);self.weak.assert_called_once()
 def test_wrong_period_cannot_be_bypassed(self):
  d=self.ask(self.f.q.replace('2025–2026','2024–2025'));self.assertNotIn('14 ngày',d['answer']);self.assertNotIn('Đoạn lưu trữ không trả lời',d['answer']);self.weak.assert_called_once()
 def test_changed_source_cannot_be_bypassed(self):
  self.f.p.write_text(self.f.text+' sửa',encoding='utf8');d=self.ask(self.f.q);self.assertNotIn('14 ngày',d['answer']);self.assertNotIn('Đoạn lưu trữ không trả lời',d['answer']);self.weak.assert_called_once()
if __name__=='__main__':unittest.main()
