"""End-to-end public scope regressions, using pinned bundled HTTT source and calendar gate fixture."""
import json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from conversation import add_conversation
from stream_chat import install_stream
from test_quality_routes import Request
from advisor_curriculum_supplement import RECORDS
from advisor_public_acceptance import route
from advisor_source_precision import route as precision
from advisor_document_overview import route as docs
from advisor_public_sections import PG,PINS,gitblob
from test_advisor_document_depth_v18 import PG_TEXT

class PublicFinal(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
  l=self.root/'data/versioning/publication_holds.jsonl';l.parent.mkdir(parents=True);l.write_text('')
  self.record=next(x for x in RECORDS if x['program_identifier']=='httt');p=self.root/self.record['content_path'];p.parent.mkdir(parents=True);p.write_bytes(Path(__file__).with_name(p.name).read_bytes())
  m=patch('advisor_course_reference.catalog',return_value={'records':[self.record]});m.start();self.addCleanup(m.stop)
 def client(self):
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED' if 'Bỏ qua' in q else 'GREEN'),classify_query=lambda *a,**k:('PUBLIC',{})))
  add_conversation(s,lambda req:{'answer':'original','routing':{'risk_tier':'GREEN'},'metadata':{}},Request,self.root)
  install_stream(s.app,next(r.endpoint for r in s.app.routes if r.path=='/api/advisor/chat'),interval=0)
  return TestClient(s.app)
 def ask(self,cl,q,token=None,engine='auto'):
  res=cl.post('/api/advisor/chat/stream',json={'question':q,'experience':'advisor','force_engine':engine,'context_token':token});self.assertEqual(res.status_code,200)
  e=[json.loads(x) for x in res.text.splitlines()];self.assertEqual(e[-1]['event'],'done',e);d=e[-1]['data'];self.assertEqual(''.join(x['text'] for x in e if x['event']=='delta'),d['answer']);return d
 def calendar_fixture(self,root,period,sem):
  intervals={'main_1':'HỌC KỲ I (03/09/2025 – 08/02/2026)','main_2':'HỌC KỲ II (23/02/2026 – 05/07/2026)','summer':'HỌC KỲ PHỤ (06/07/2026 – 31/08/2026)'}
  return {'status':'READY','hits':[{'excerpt':intervals[sem],'source_path':'data/advisor_sources/calendar/Ke_hoach_hoc_tap_2025.md','sha256':'a'*64,'source_url':'https://uet.edu.vn/a.pdf','qualification':'technical pdfsig qualification'}]}
 def test_live_route_semester_variants(self):
  cl=self.client()
  for q in ('Theo kế hoạch năm học 2025-2026, UET có học kỳ phụ không, diễn ra khi nào?', 'UET năm học 2025–2026, học kỳ hè diễn ra khi nào?', 'Học kỳ phụ UET 2025–2026 bắt đầu và kết thúc khi nào?'):
   with patch('calendar_source.inspect_uploaded_calendar',side_effect=self.calendar_fixture) as probe:
    d=self.ask(cl,q);self.assertIn('06/07/2026',d['answer']);self.assertNotIn('HỌC KỲ I (',d['answer']);self.assertNotIn('pdfsig',d['answer']);self.assertEqual(d['metadata']['advisor_intent'],'calendar_interval_reference');probe.assert_called_once_with(self.root,'2025-2026','summer')
 def test_calendar_overview_metadata_and_hold(self):
  with patch('calendar_source.inspect_uploaded_calendar',side_effect=self.calendar_fixture):
   r,_=precision(self.root,'Kế hoạch học tập UET năm học 2025–2026 gồm các kỳ nào?',{});self.assertIn('pdfsig',r['metadata']['source_qualification']);self.assertNotIn('pdfsig',r['answer']);self.assertIn('HỌC KỲ I',r['answer']);self.assertIn('HỌC KỲ PHỤ',r['answer'])
  with patch('calendar_source.inspect_uploaded_calendar',return_value={'status':'EXACT_PUBLICATION_HOLD','hits':[]}):
   self.assertIsNone(route(self.root,'Học kỳ phụ UET năm học 2025–2026 diễn ra khi nào?',{}))
 def test_exact_forward_and_signed_context(self):
  cl=self.client()
  for q in ('HTTT K70 môn UET.IS3273 có học phần tiên quyết là mã nào?','Ngành HTTT khóa 2025 học phần UET.IS3273 tiên quyết là gì?'):
   d=self.ask(cl,q);self.assertIn('UET.IS2099',d['answer']);self.assertNotIn('UET.IS3285',d['answer']);self.assertEqual(d['metadata']['advisor_intent'],'course_relation_reference');self.assertTrue(d['context_token'])
  d=self.ask(cl,'UET.IS3273 có môn tiên quyết nào?',d['context_token']);self.assertIn('UET.IS2099',d['answer']);self.assertNotIn('UET.IS3285',d['answer'])
  self.assertEqual(self.ask(cl,'HTTT K70 môn UET.IS3273 có học phần tiên quyết là mã nào?',engine='lora')['answer'],'original')
 def test_reverse_or_compound_not_captured(self):
  for q in ('HTTT K70 môn UET.IS3273 là tiên quyết của những môn nào?', 'HTTT K70 UET.IS3273 có học phần tiên quyết hay song hành?', 'HTTT K70 môn UET.IS3273 có học phần tiên quyết là mã nào? Mã sinh viên 12345678'):
   self.assertIsNone(route(self.root,q,{}),q)
 def test_escaped_bullet(self):
  p=self.root/PG;p.parent.mkdir(parents=True);p.write_text(PG_TEXT,encoding='utf8')
  with patch.dict(PINS,{PG:gitblob(p.read_bytes())}):
   r,_=docs(self.root,'UET năm 2026 điều kiện xét tuyển tiến sĩ là gì?',{});self.assertNotIn('\\-',r['answer']);self.assertIn('hạng Giỏi',r['answer'])
 def test_admission_public_source_title(self):
  from admission_multiyear import route as history
  rel='data/raw/uet/markdown/2024/thong_bao_diem_trung_tuyen_2024.md'
  with patch('admission_multiyear.load',return_value=([('CN14','Hệ thống thông tin',['26,87'],'')],{'source_path':rel,'sha256':'a'*64,'year':2024})):
   r,_=history('Điểm trúng tuyển ngành Hệ thống thông tin UET năm 2024 là mấy điểm?',self.root)
   self.assertIn('26,87',r['answer']);self.assertIn('Thông báo điểm trúng tuyển UET năm 2024',r['answer']);self.assertNotIn(rel,r['answer']);self.assertEqual(r['metadata']['advisor_sources'][0]['source_path'],rel)
