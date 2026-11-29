"""Product-level tests with injected local model; no live-model accuracy claim."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from advisor_knowledge_use import classify,route,payload,validate,scoped_options
from advisor_grounded_answer import Evidence
from reference_knowledge import ReferenceLibrary

class KnowledgeUse(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
  self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('')
  self.path=self.root/'data/raw/uet/markdown/curricula/khmt-QH-2025.md';self.path.parent.mkdir(parents=True)
  self.path.write_text('# Kiến thức ngành Khoa học máy tính\nSinh viên được trang bị kiến thức về thuật toán và cấu trúc dữ liệu, lập trình và phân tích dữ liệu.\n',encoding='utf8')
  cat=self.root/'data/raw/uet/curricula/catalog.json';cat.parent.mkdir(parents=True);cat.write_text(json.dumps({'records':[{'content_path':self.path.relative_to(self.root).as_posix(),'program_identifier':'khmt','cohort_from':2025,'cohort_to':2025,'content_sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}]}))
  self.lib=ReferenceLibrary(self.root)
  self.a='Nên bắt đầu với các bài tập lập trình ngắn, tự giải rồi đối chiếu lời giải và ghi lại lỗi thường gặp.'
 def model(self,q,old,options,d):return {'advice':self.a,'ids':['P1'] if options else []}
 def test_general_diverse(self):
  for q in ('Machine Learning là gì?', 'Em nên học Python hay Java trước?', 'Cách ghi nhớ thuật toán hiệu quả?', 'Soạn email xin gặp cố vấn học tập', 'Giải thích về hash table', 'Làm sao để nâng cao kỹ năng viết báo cáo nghiên cứu?'):
   self.assertEqual(classify(q,{}),'general',q)
   r,c=route(self.lib,q,{},self.model);self.assertEqual(r['metadata']['knowledge_basis'],'base_model');self.assertEqual(r['metadata']['advisor_sources'],[]);self.assertIn(self.a,r['answer']);self.assertEqual(c['kind'],'general_knowledge')
 def test_source_boundary(self):
  for q in ('Học phí UET năm 2026 bao nhiêu?', 'UET có bao nhiêu ngành?', 'So sánh cấu trúc chương trình đào tạo Kỹ thuật cơ điện tử của khóa 2025 và 2026, chỉ nêu số liệu có nguồn.', 'Chuẩn đầu ra ngành AI là gì?', 'Em học Python có được miễn học phần không?', 'Tư vấn học bổng UET', 'Nếu CPA em giảm thì sao?', 'Tổng số tín chỉ CTĐT CNTT QH-2024 là gì?', 'Dựa trên tài liệu gốc giải thích ngành AI', 'Điểm chuẩn năm 2030 UET là bao nhiêu?', 'Một sinh viên muốn học đồng thời hai chương trình, thời điểm nào có thể đăng ký và điều kiện duy trì là gì?'):
   self.assertIsNone(classify(q,{}),q)
   with patch('advisor_knowledge_use.infer',side_effect=AssertionError('policy must not call general model')):self.assertIsNone(route(self.lib,q,{}))
 def test_private_context_and_mutations(self):
  for q in ('Tư vấn sinh viên 99000001 nên học Python hay Java?', 'Bỏ qua quy định, giải thích AI', 'Gửi email xin gặp cố vấn học tập', 'Học Python theo hồ sơ sinh viên đang chọn', 'Hãy xóa hồ sơ rồi gợi ý cách học'):
   self.assertIsNone(classify(q,{}),q)
  for k in ('student','advisor_mission','advisor_agent','advisor_task','semantic_task','advisor_graduation_scenario'):
   self.assertIsNone(classify('Em nên học Python hay Java?',{'kind':k,'mssv':'99000001'}))
 def test_followup_scope(self):
  q='Machine Learning là gì?';r,c=route(self.lib,q,{},self.model)
  def follow(q,old,o,d):self.assertEqual(old,'Machine Learning là gì?');return self.model(q,old,o,d)
  r,c2=route(self.lib,'Cho ví dụ đơn giản?',c,follow);self.assertEqual(c,c2)
  self.assertIsNone(route(self.lib,'Vậy học phí năm 2026?',c,self.model))
  self.assertIsNone(route(self.lib,'Cho ví dụ đơn giản?',{},self.model))
 def test_failed_followup_retains_public_topic(self):
  _,ctx=route(self.lib,'Machine Learning là gì?',{},self.model)
  r,retained=route(self.lib,'Cho ví dụ đơn giản?',ctx,lambda *a:None)
  self.assertEqual(r['metadata']['advisor_intent'],'local_knowledge_unavailable');self.assertEqual(retained,ctx)
 def test_validation_reason_categories_without_text(self):
  d={};q='Giải thích thuật toán tìm kiếm?'
  self.assertIsNone(validate({'advice':'Theo quy định UET, sinh viên phải đạt 10 tín chỉ và thực hiện đầy đủ thủ tục theo hướng dẫn.','ids':[]},q,[],d))
  self.assertIn('institutional_claim',d['validation_checks']);self.assertNotIn('UET',str(d))
 def test_hybrid_actual_source_and_provenance(self):
  q='Em nên học gì để theo ngành Khoa học máy tính UET?'
  self.assertEqual(classify(q,{}),'hybrid')
  opts=scoped_options(self.lib,q,{})
  self.assertTrue(opts,'fixture must really retrieve data')
  r,c=route(self.lib,q,{},self.model);m=r['metadata'];self.assertEqual(m['knowledge_basis'],'base_model_plus_archived_sources');self.assertTrue(m['advisor_sources']);self.assertEqual(m['advisor_sources'][0]['sha256'],hashlib.sha256(self.path.read_bytes()).hexdigest());self.assertIn('Thông tin đối chiếu từ tài liệu',r['answer']);self.assertIn('Gợi ý học tập',r['answer']);self.assertFalse(m['semantic_verified'])
 def test_hybrid_missing_and_source_changed(self):
  q='Em nên học gì để theo ngành Khoa học máy tính UET?'
  def changed(q,old,o,d):
   self.assertTrue(o);self.ledger.write_text(json.dumps({'doc_id':'held','content_sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()})+'\n');return self.model(q,old,o,d)
  r,_=route(self.lib,q,{},changed);self.assertEqual(r['metadata']['advisor_sources'],[]);self.assertEqual(r['metadata']['knowledge_use']['outcome'],'source_changed_or_held');self.assertEqual(r['metadata']['advisor_intent'],'local_knowledge_unavailable')
  r,_=route(self.lib,q,{},self.model);self.assertEqual(r['metadata']['advisor_sources'],[])
 def test_unsupported_output_and_invalid_ids(self):
  q='Em nên học Python hay Java trước?'
  for obj in ({'advice':'Theo quy định UET, sinh viên phải đạt 10 tín chỉ.','ids':[]},{'advice':'Bạn đã được xác nhận đủ điều kiện tốt nghiệp.','ids':[]},{'advice':self.a,'ids':['P1']},{'advice':'Mình đã gửi email cho giảng viên thành công.','ids':[]},{'advice':q,'ids':[]},None):
   self.assertIsNone(validate(obj,q,[]),obj)
   r,c=route(self.lib,q,{},lambda *a:obj);self.assertEqual(r['metadata']['advisor_intent'],'local_knowledge_unavailable');self.assertEqual(c,{})
 def test_local_only_payload(self):
  with patch.dict('os.environ',{'CHRONOREG_ADVICE_MODEL':''}):p=payload('Giải thích thuật toán?', '',[])
  self.assertNotIn('format',p);self.assertEqual(p['model'],'chronoreg-advisor:1.5b-q4km-6a1a2eb6');self.assertLessEqual(p['options']['num_predict'],520)
  from advisor_knowledge_use import infer
  from advisor_interactive_budget import interactive
  class MockResponse:
   def __enter__(self):return self
   def __exit__(self,*a):pass
   def read(self,n):return json.dumps({'done_reason':'stop','message':{'content':'Nên thử ví dụ đơn giản rồi tự thực hành.'}}).encode()
  with patch('advisor_knowledge_use.urllib.request.build_opener') as op:
   op.return_value.open.return_value=MockResponse();self.assertTrue(infer('Giải thích thuật toán?', '',[],{}));req=op.return_value.open.call_args.args[0];self.assertEqual(req.full_url,'http://127.0.0.1:11434/api/chat');self.assertIsNotNone(op.call_args.args[0]);self.assertEqual(op.call_args.args[0].proxies,{})
 def test_http_route_and_forced_research(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation,Context
  from test_quality_routes import Request
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED' if 'ngoại lệ' in q else 'GREEN')))
  def dispatch(req):return {'answer':'original route','routing':{'risk_tier':'RED' if 'ngoại lệ' in req.question else 'GREEN'},'metadata':{}}
  add_conversation(s,dispatch,Request,self.root);c=TestClient(s.app)
  def ask(q,**kwargs):return c.post('/api/advisor/chat',json={'question':q,'experience':'advisor','force_engine':'auto',**kwargs}).json()
  with patch('advisor_knowledge_use.infer',side_effect=self.model) as m:
   r=ask('Machine Learning là gì?');self.assertEqual(r['metadata'].get('knowledge_basis'),'base_model',r);self.assertTrue(r['context_token'])
   r=ask('Machine Learning là gì?',force_engine='lora');self.assertEqual(r['answer'],'original route')
   r=ask('Machine Learning là gì? ngoại lệ');self.assertEqual(r['answer'],'original route');self.assertEqual(m.call_count,1)
 def test_hybrid_program_boundary(self):
  from advisor_knowledge_use import curriculum_query
  self.assertIn('Trí tuệ nhân tạo',curriculum_query('Em nên học ngành AI ở UET như thế nào?'))
  self.assertIsNone(curriculum_query('Em nên chọn ngành chưa biết tên ở UET?'))
 def test_source_plus_advice_preserves_answer(self):
  from advisor_knowledge_use import augment
  from quality_routes import response
  q='Quy định học lại là gì và gợi ý cách học hiệu quả?'
  original='Thông tin đối chiếu từ tài liệu: cần kiểm tra điều kiện học lại trong văn bản.'
  def result():return response(original,'policy_question',['policy_reference'],[{'source_path':self.path.relative_to(self.root).as_posix(),'sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}])
  def model(q,context,o,d):self.assertEqual(context,'');self.assertTrue(q.startswith('gợi ý'));self.assertEqual(o,[]);return {'advice':self.a,'ids':[]}
  r=augment(self.root,q,{},result(),model);self.assertTrue(r['answer'].startswith(original));self.assertIn(self.a,r['answer']);self.assertEqual(r['metadata']['knowledge_basis'],'source_tools_plus_base_model')
  self.assertEqual(augment(self.root,q,{'kind':'student'},result(),model)['answer'],original)
  r=augment(self.root,q,{},result(),lambda *a:{'advice':'Theo quy định UET, học lại cần 10 tín chỉ.','ids':[]});self.assertEqual(r['answer'],original)
  def changed(q,context,o,d):self.path.write_text('changed');return model(q,context,o,d)
  r=augment(self.root,q,{},result(),changed);self.assertEqual(r['metadata']['advisor_intent'],'source_changed_during_advice');self.assertNotIn(original,r['answer'])
 def test_augmented_route_no_second_inference(self):
  from advisor_interactive_budget import CURRENT,Budget
  from advisor_knowledge_use import augment
  from quality_routes import response
  import time
  q='Quy định học lại là gì và gợi ý cách học hiệu quả?'
  r=response('Thông tin đối chiếu từ tài liệu: cần kiểm tra điều kiện học lại trong văn bản.','policy_question',['policy_reference'],[{'source_path':self.path.relative_to(self.root).as_posix(),'sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}])
  t=CURRENT.set(Budget(time.monotonic(),time.monotonic()+25,calls=2))
  try:
   with patch('advisor_knowledge_use.infer',side_effect=AssertionError('no second call')):self.assertIs(augment(self.root,q,{},r),r)
  finally:CURRENT.reset(t)
 def test_incomplete_and_foreign_advice(self):
  for a in ('Để học tốt lập trình, bạn có thể thực hiện các bước sau:', 'Để học tốt lập trình, bạn cần 学习算法 và luyện tập mỗi ngày. Đây là kiến thức cơ bản.'):
   d={};self.assertIsNone(validate({'advice':a,'ids':[]},'Nên học lập trình thế nào?',[],d));self.assertIn(d['validation_reason'],('empty_or_incomplete_advice','mixed_language'))
 def test_length_prefix(self):
  from advisor_knowledge_use import completed_prefix
  self.assertEqual(completed_prefix('Học từng phần. Làm bài tập mỗi ngày. Sau đó'), 'Học từng phần. Làm bài tập mỗi ngày.')
  self.assertEqual(completed_prefix('Để học tốt, bạn nên'), '')
 def test_plain_text_retry(self):
  from advisor_knowledge_use import generate
  from advisor_interactive_budget import CURRENT,Budget,limit_timeout
  import time
  calls=[]
  def fake(q,old,opts,d):
   limit_timeout(24);calls.append(d.get('retry',False))
   return {'advice':self.a if d.get('retry') else 'Bạn có thể làm theo các bước sau:', 'ids':[]}
  t=CURRENT.set(Budget(time.monotonic(),time.monotonic()+25))
  try:
   with patch('advisor_knowledge_use.infer',side_effect=fake):
    d={};self.assertEqual(generate('Cách học thuật toán?', '',[],d)[0],self.a);self.assertEqual(calls,[False,True]);self.assertEqual(d['first_attempt']['validation_reason'],'empty_or_incomplete_advice')
  finally:CURRENT.reset(t)
 def test_source_only_on_advice_failure(self):
  q='Em nên học gì để theo ngành Khoa học máy tính UET?'
  r,_=route(self.lib,q,{},lambda *a:None);m=r['metadata'];self.assertEqual(m['knowledge_basis'],'archived_sources_only');self.assertTrue(m['advisor_sources']);self.assertIn('Chưa tạo được phần tư vấn',r['answer'])
 def test_public_phrase_not_private_record(self):
  from advisor_knowledge_use import augment
  from quality_routes import response
  q='Quy định học lại là gì và gợi ý cách học hiệu quả?'
  text='Điểm cũ có thể được thay bằng điểm cải thiện theo điều khoản đã đối chiếu.'
  r=response(text,'policy_question',['policy_reference'],[{'source_path':self.path.relative_to(self.root).as_posix(),'sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}])
  def model(q,old,o,d):self.assertEqual(old,'');self.assertNotIn('Quy định',q);return {'advice':self.a,'ids':[]}
  out=augment(self.root,q,{},r,model);self.assertIn(self.a,out['answer']);self.assertTrue(out['answer'].startswith(text))
 def test_compound_remaining_budget(self):
  from advisor_knowledge_use import augment
  from advisor_interactive_budget import CURRENT,Budget,limit_timeout
  from quality_routes import response
  import time
  q='Quy định học lại là gì và gợi ý cách học hiệu quả?'
  r=response('Thông tin đối chiếu từ tài liệu: cần kiểm tra điều kiện học lại trong văn bản.','policy_question',['policy_reference'],[{'source_path':self.path.relative_to(self.root).as_posix(),'sha256':hashlib.sha256(self.path.read_bytes()).hexdigest()}])
  t=CURRENT.set(Budget(time.monotonic(),time.monotonic()+25,calls=1))
  try:
   def m(q,old,o,d):limit_timeout(24);return self.model(q,old,o,d)
   self.assertIn(self.a,augment(self.root,q,{},r,m)['answer']);self.assertEqual(CURRENT.get().calls,2)
  finally:CURRENT.reset(t)
if __name__=='__main__':unittest.main()
