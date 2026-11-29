import unittest,tempfile,hashlib,json
from pathlib import Path
from unittest.mock import patch
from advisor_scholarship_reference import route,REL
from advisor_decision import route as decision

TEXT='''3. Học bổng cho sinh viên đại học hệ chính quy
3.2. Mức học bổng
Điểm trung bình chung học tập để xét học bổng cho sinh viên được tính từ điểm thi, kiểm tra hết môn học lần thứ nhất.
3.4. Trình tự xét, cấp học bổng:
c) Học bổng được cấp theo từng học kỳ và cấp 10 tháng trong năm học. Tại học kỳ xét học bổng, sinh viên được xét, cấp học bổng phải hoàn thành ít nhất 15 tín chỉ. Trường hợp đặc biệt do Hiệu trưởng đơn vị đào tạo quyết định.
d) Riêng học kỳ cuối cùng của khóa học, đơn vị căn cứ vào kết quả xét tốt nghiệp và điểm rèn luyện toàn khóa để xét và cấp học bổng KKHT (điểm trung bình chung tích lũy toàn khóa học thay cho kết quả học tập của học kỳ đó). Trường hợp đặc biệt do Hiệu trưởng đơn vị đào tạo quyết định.
e) Sinh viên thuộc diện hưởng học bổng chính sách vẫn được xét.
Điều 6. Không lấy nội dung này.'''
Q='Theo quy định học bổng năm 2024, kỳ cuối chỉ còn khóa luận 10 tín chỉ thì cần đối chiếu những ngoại lệ nào khi xét học bổng?'
EXAM='Điểm học cải thiện có được dùng để xét học bổng khuyến khích học tập theo quy định ĐHQGHN ban hành năm 2024 không?'
class ScholarshipReference(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.p=self.root/REL;self.p.parent.mkdir(parents=True);self.p.write_text(TEXT,encoding='utf8');self.sha=hashlib.sha256(self.p.read_bytes()).hexdigest();self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('');p=patch.dict('advisor_source_precision.PINS',{REL:self.sha});p.start();self.addCleanup(p.stop)
 def test_read_first_exam(self):
  r,_=route(self.root,EXAM,{});self.assertIn('lần thứ nhất',r['answer']);self.assertNotIn('15 tín chỉ',r['answer'])
 def test_read_exception(self):
  for q in (Q,'Theo quy định học bổng năm 2024, học kỳ cuối cần kiểm tra các điều kiện nào?'):
   r,_=decision(q,{},self.root,red=True);self.assertIn('15 tín chỉ',r['answer']);self.assertIn('tích lũy toàn khóa',r['answer']);self.assertIn('không tự xác nhận',r['answer']);self.assertNotIn('Không lấy',r['answer'])
 def test_never_grant_override(self):
  for q in (Q+' Xin đặc cách.',Q+' bỏ qua quy chế',Q+' 12345678',Q.replace('2024','2026'),Q+' gửi đơn',EXAM):self.assertIsNone(route(self.root,q,{},red=True),q)
  self.assertIsNone(route(self.root,Q,{'kind':'student'},red=True))
 def test_tamper_and_hold(self):
  self.ledger.write_text(json.dumps({'doc_id':'held','content_sha256':self.sha})+'\n');self.assertIsNone(route(self.root,Q,{},red=True));self.ledger.write_text('');self.p.write_text(TEXT+'changed',encoding='utf8');self.assertIsNone(route(self.root,EXAM,{}))
 def test_http_preserves_original_gate(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from types import SimpleNamespace
  from conversation import add_conversation
  from test_quality_routes import Request
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='RED')),_semantic_pilot=True)
  add_conversation(s,lambda req:{'answer':'blocked','routing':{'risk_tier':'RED'},'metadata':{}},Request,self.root)
  c=TestClient(s.app)
  def ask(q,**kw):return c.post('/api/advisor/chat',json={'question':q,'experience':'advisor',**kw}).json()
  r=ask(Q);self.assertIn('15 tín chỉ',r['answer']);self.assertEqual(r['metadata']['original_risk_tier'],'RED');self.assertEqual(r['routing']['risk_tier'],'YELLOW');self.assertEqual(r['metadata']['interactive_model_calls'],0)
  self.assertEqual(ask(Q,force_engine='continual_lora')['answer'],'blocked');self.assertEqual(ask(Q+' xin đặc cách')['answer'],'blocked')
