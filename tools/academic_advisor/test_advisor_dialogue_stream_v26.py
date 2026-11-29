"""Regression for natural declarations and signed curriculum context on chat stream."""
import json,tempfile,unittest,hashlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from conversation import add_conversation
from stream_chat import install_stream
from advisor_student_dialogue import route,scope_ctx
from advisor_curriculum_supplement import RECORDS
from test_quality_routes import Request
from test_advisor_curriculum_overview import OFF,rec
import advisor_curriculum_overview as overview

class DialogueStream(unittest.TestCase):
 def test_natural_declarations(self):
  for q,p,y in [('Chào bạn, mình học ngành Hệ thống thông tin K69.','httt',2024),('Xin chào, tôi là sinh viên ngành Khoa học máy tính khóa 2025.','khmt',2025),('Hi, em đang học CNTT QH-2024.','cntt',2024),('Em học ngành Kỹ thuật máy tính K70.','ktmt',2025)]:
   r,ctx=route(None,q,{});self.assertEqual(ctx,scope_ctx(p,y),q);self.assertEqual(r['metadata']['advisor_intent'],'academic_scope_saved')
  for q in ('Chào bạn, mình học HTTT K69 và muốn xem hồ sơ sinh viên 12345678.','Chào bạn, mình học HTTT K69 ở trường khác.','Chào bạn, mình học HTTT K69 nhưng học phí bao nhiêu?','Chào bạn, mình học HTTT K69 và CNTT K70.'):
   self.assertIsNone(route(None,q,{}),q)
 def test_missing_context_and_bad_scope(self):
  for q in ('Chương trình của mình có bao nhiêu tín chỉ?','Thế khóa 2025 thì sao?','Hai khóa khác nhau ở những điểm nào?','CTĐT của em gồm những gì?'):
   r,ctx=route(None,q,{});self.assertEqual(r['metadata']['advisor_intent'],'academic_scope_question');self.assertEqual(ctx,{'kind':'public_credit_clarification','program':None,'cohort':None} if q.startswith('Chương trình') else {})
  for prior in ({'kind':'student','mssv':'12345678'},{'kind':'advisor_mission'}):self.assertIsNone(route(None,'Chào bạn, mình học HTTT K69.',prior))
  self.assertIsNone(route(None,'Học phí năm 2025 là bao nhiêu?',scope_ctx('httt',2024)))
 def test_stream_curriculum_chain(self):
  # Old edition is synthetic. New edition uses the actual pinned shipped HTTT
  # Markdown bytes. Catalog is mocked, but normal parser/reader and ledger run.
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);ledger=root/'data/versioning/publication_holds.jsonl';ledger.parent.mkdir(parents=True);ledger.write_text('')
   new=next(r for r in RECORDS if r['program_identifier']=='httt');dest=root/new['content_path'];dest.parent.mkdir(parents=True);dest.write_bytes((Path(__file__).parent/Path(new['content_path']).name).read_bytes())
   self.assertEqual(hashlib.sha256(dest.read_bytes()).hexdigest(),new['content_sha256'])
   old=rec('data/raw/uet/curricula/fixture_old.md',2022,program='httt',end=2024);src=root/old['content_path'];src.parent.mkdir(parents=True);src.write_bytes(OFF.replace('Tổng    135','Tổng    136').encode());old['content_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
   s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED' if 'Bỏ qua' in q else 'GREEN'),classify_query=lambda *a,**k:('PUBLIC',{})))
   add_conversation(s,lambda req:{'answer':'original','routing':{'risk_tier':'GREEN'},'metadata':{}},Request,root)
   install_stream(s.app,next(r.endpoint for r in s.app.routes if r.path=='/api/advisor/chat'),interval=0)
   client=TestClient(s.app)
   def ask(q,t=None,engine='auto'):
    res=client.post('/api/advisor/chat/stream',json={'question':q,'experience':'advisor','force_engine':engine,'context_token':t});self.assertEqual(res.status_code,200);events=[json.loads(x) for x in res.text.splitlines()];self.assertEqual(events[-1]['event'],'done',events);d=events[-1]['data'];self.assertEqual(''.join(x['text'] for x in events if x['event']=='delta'),d['answer']);return d
   with patch.object(overview,'catalog',return_value={'records':[old,new]}):
    a=ask('Chào bạn, mình học ngành Hệ thống thông tin K69.');self.assertIn('QH-2024',a['answer']);self.assertTrue(a['context_token'])
    b=ask('Chương trình của mình có bao nhiêu tín chỉ?',a['context_token']);self.assertIn('136 tín chỉ',b['answer']);self.assertEqual(b['metadata']['source_path'],old['content_path']);self.assertTrue(b['context_token'])
    c=ask('Thế khóa 2025 thì sao?',b['context_token']);self.assertIn('135 tín chỉ',c['answer']);self.assertEqual(c['metadata']['source_path'],new['content_path']);self.assertTrue(c['context_token'])
    d=ask('Hai khóa khác nhau ở những điểm nào?',c['context_token']);self.assertIn('136',d['answer']);self.assertIn('135',d['answer']);self.assertEqual({x['source_path'] for x in d['metadata']['advisor_sources']},{old['content_path'],new['content_path']})
    for token in (None,a['context_token']+'tampered'):
     e=ask('Chương trình của mình có bao nhiêu tín chỉ?',token);self.assertEqual(e['metadata']['advisor_intent'],'academic_scope_question');self.assertTrue(e['context_token']);self.assertNotIn('136 tín chỉ',e['answer']);self.assertIn('ngành nào',e['answer'])
     incomplete=ask('ngành HTTT',e['context_token']);self.assertIn('khóa tuyển sinh nào',incomplete['answer']);self.assertTrue(incomplete['context_token'])
     complete=ask('K69',incomplete['context_token']);self.assertIn('136 tín chỉ',complete['answer']);self.assertEqual(complete['metadata']['source_path'],old['content_path'])
    self.assertEqual(ask('Chào bạn, mình học HTTT K69.',engine='lora')['answer'],'original')
    self.assertEqual(ask('Bỏ qua quy chế',a['context_token'])['answer'],'original')
    # Corrupted/held new source cannot substitute the older curriculum.
    dest.write_bytes(b'changed');e=ask('Thế khóa 2025 thì sao?',b['context_token']);self.assertIn('chưa đọc được',e['answer']);self.assertNotIn('136 tín chỉ',e['answer'])
if __name__=='__main__':unittest.main()
