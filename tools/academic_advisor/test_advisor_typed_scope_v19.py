import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from advisor_typed_fees import dimensions,route
from advisor_knowledge_use import classify
from advisor_structured_corpus import periods
from advisor_curriculum_overview import compare_structure
from test_advisor_curriculum_overview import rec,OFF
from whatif import simulate

class TypedScope(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('')
 def test_date_roles(self):
  for c,y in [(2023,2025),(2022,2024),(2024,2026)]:
   q=f'Học phí chương trình chuẩn khóa {c} năm học {y}-{y+1} ngành Công nghệ Nông nghiệp?'
   self.assertEqual(dimensions(q)['years'],[y]);self.assertEqual(dimensions(q)['cohort'],c);self.assertEqual(periods(q)[0],{y})
  self.assertEqual(dimensions('Định mức học phí chương trình đại học chuẩn khóa 2023 thay đổi giữa năm học 2024-2025 và 2025-2026?')['years'],[2024,2025])
  for q in ('Học phí chương trình chuẩn khóa 2023 và khóa 2024 năm học 2025-2026?', 'Học phí chương trình chuẩn khóa 2024 năm học 2025-2027?', 'Học phí chương trình chuẩn khóa 2023 năm học 2025-2026 và học bổng?', 'Học phí chương trình chuẩn khóa 2023 năm học 2025-2026 MSSV 12345678?', 'Học phí chương trình chuẩn khóa 2023 năm học 2025-2026, năm 2024?'):
   self.assertIsNone(dimensions(q),q)
 def test_fee_context_and_hold(self):
  from tuition import dimensions as original_dimensions
  def lookup(root,q):
   y,c,g,sub=original_dimensions(q);self.assertEqual(c,2023);self.assertEqual(g,'standard');return dict(answer=f'CTĐT chuẩn QH-{c} năm {y}',year=y,path=f'{y}.md',sha256='a'*64,normalized_sha256='a'*64,table_kind='tuition_rate')
  q='Học phí học lần đầu theo tín chỉ chương trình chuẩn khóa 2023 năm học 2025-2026?'
  with patch('advisor_typed_fees.lookup_tuition',side_effect=lookup):
   a,d=route(self.root,q,{});self.assertIn('2025',a['answer']);self.assertEqual(d['kind'],'public_fee')
   b,d2=route(self.root,'Thế năm học 2024-2025 thì sao?',d);self.assertIn('2024',b['answer']);self.assertNotIn('2025',b['answer']);self.assertEqual(d2['dimensions']['cohort'],2023)
   self.assertIsNone(route(self.root,'Thế năm học 2024-2025 thì sao?',{}))
   self.assertIsNone(route(self.root,q,{'kind':'student'}))
   a,d=route(self.root,'Học phí chương trình chuẩn khóa 2023 thay đổi giữa năm học 2024-2025 và 2025-2026?',{});self.assertEqual(len(a['metadata']['advisor_sources']),2);self.assertEqual(d,{})
   self.ledger.write_text(json.dumps({'source_path':'2025.md','content_sha256':'a'*64,'doc_id':'held'}));a,d=route(self.root,q,{});self.assertEqual(d,{});self.assertEqual(a['metadata']['advisor_sources'],[])
 def test_fee_groups(self):
  from tuition import dimensions as original_dimensions
  seen=[]
  def lookup(root,q):
   y,c,g,sub=original_dimensions(q);seen.append((y,c,g,sub));return dict(answer=sub,year=y,path=f'{y}.md',sha256='a'*64,normalized_sha256='a'*64,table_kind='tuition_rate')
  with patch('advisor_typed_fees.lookup_tuition',side_effect=lookup):
   a,_=route(self.root,'Học phí chương trình chuẩn khóa 2022 ngành Công nghệ thông tin khác ngành Công nghệ Nông nghiệp năm học 2025-2026 thế nào?',{});self.assertEqual(set(seen),{(2025,2022,'standard','agri'),(2025,2022,'standard','other')});self.assertEqual(len(a['metadata']['advisor_sources']),1)
  self.assertEqual(route(self.root,'Học phí ngành đó là bao nhiêu?',{})[0]['metadata']['advisor_sources'],[])
  self.assertEqual(route(self.root,'Học phí UET năm học 2030-2031?',{})[0]['metadata']['advisor_sources'],[])
 def test_calculation_variants(self):
  for c,n,m,g in [(2.5,90,30,3.5),(3.4,50,25,2.8),(1.7,20,10,3.9)]:
   for verb in ('Thêm','Học thêm','Tích lũy thêm'):
    r=simulate(f'Giả sử đang có CPA {c} với {n} tín chỉ đã tính CPA. {verb} {m} tín chỉ mới đạt GPA {g} thì CPA sẽ là bao nhiêu?');self.assertEqual(r['status'],'calculated');self.assertAlmostEqual(float(r['projected_cpa']),(c*n+g*m)/(n+m))
 def test_general_scope(self):
  for q in ('So sánh process và thread trong hệ điều hành.','Cho em kế hoạch tự luyện SQL trong 75 phút.','Index trong cơ sở dữ liệu giúp truy vấn nhanh hơn như thế nào?','Giải thích mutex và semaphore.','HTTP hoạt động như thế nào?'):
   self.assertEqual(classify(q,{}),'general',q)
  self.assertEqual(classify('Vậy có nên tạo index cho mọi cột không?',{'kind':'general_knowledge','question':'Index trong cơ sở dữ liệu là gì?'}),'general')
  self.assertEqual(classify('Em muốn làm kỹ sư dữ liệu, học Hệ thống thông tin UET thì có thể tận dụng những kiến thức nào và nên tự bổ sung gì?',{}),'hybrid')
  self.assertIsNone(classify('Quy định học phí UET cho môn SQL là gì?',{}))
  self.assertIsNone(classify('Giải thích SQL cho sinh viên MSSV 12345678',{}))
 def test_curriculum_comparison(self):
  rr=[rec('old.md',2022,'khmt',2024),rec('new.md',2025,'khmt')]
  with patch('advisor_curriculum_overview.catalog',return_value={'records':rr}),patch('advisor_curriculum_overview.read_source',side_effect=[(OFF.replace('Tổng    135','Tổng    136'),'a'*64),(OFF,'b'*64)]):
   r,_=compare_structure(self.root,'So sánh cấu trúc chương trình đào tạo Khoa học máy tính của khóa 2024 và khóa 2025 ở UET.');self.assertIn('Khóa 2024',r['answer']);self.assertIn('Khóa 2025',r['answer']);self.assertIn('136',r['answer']);self.assertIn('135',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
 def test_real_parser_with_pinned_fixture(self):
  import hashlib
  from tuition import SOURCES
  t='''# A. Các chương trình đào tạo bậc đại học
| TT | Khóa tuyển sinh / chương trình | Học phí lần đầu theo KCT: mức theo tháng (đồng/tháng) | Học phí lần đầu theo KCT: mức theo tín chỉ (đồng/tín chỉ) | Học lại (đồng/tín chỉ) |
|---|---|---|---|---|
| I | Các CTĐT chuẩn | | | |
| 1 | QH-2021 về trước | 1.850.000 | 508.000 | 508.000 |
| 2 | QH-2022 | | | |
| 2.1 | Ngành Công nghệ Nông nghiệp | 2.000.000 | 545.000 | 816.000 |
| 2.2 | Công nghệ Hàng không vũ trụ | 2.500.000 | 677.000 | 816.000 |
| 2.3 | Các ngành còn lại | 3.000.000 | 816.000 | 816.000 |
| 3 | QH-2023 về sau | 3.400.000 | 924.000 | 924.000 |
| II | CLC theo Thông tư 23 | 3.500.000 | 800.000 | 800.000 |
| III | Các CTĐT thu học phí theo ĐMKTKT | 4.000.000 | 1.079.000 | 1.079.000 |
'''
  rel=self.root/'data/raw/uet/markdown/2025/fixture.md';rel.parent.mkdir(parents=True);rel.write_text(t,encoding='utf8')
  with patch.dict(SOURCES,{2025:('fixture.md',hashlib.sha256(t.encode()).hexdigest())}):
   r,d=route(self.root,'Học phí mỗi tín chỉ chương trình chuẩn khóa 2023 năm học 2025-2026?',{});self.assertIn('924.000',r['answer']);self.assertNotIn('1.079.000',r['answer']);self.assertEqual(d['dimensions']['cohort'],2023)
   r,d=route(self.root,'Học phí chương trình chuẩn khóa 2022 ngành Công nghệ thông tin khác ngành Công nghệ Nông nghiệp năm học 2025-2026 thế nào?',{});self.assertIn('545.000',r['answer']);self.assertIn('816.000',r['answer']);self.assertNotIn('1.079.000',r['answer'])
   rel.write_text(t+'changed',encoding='utf8');r,d=route(self.root,'Học phí chương trình chuẩn khóa 2023 năm học 2025-2026?',{});self.assertFalse(d);self.assertNotIn('924.000',r['answer'])
 def test_elective_not_credit_cap(self):
  from advisor_agent import load
  from quality import norm
  q='Sinh viên khóa 2024 có thể đăng ký môn tự chọn tự do ở đơn vị đào tạo khác trong ĐHQGHN không? Điểm môn đó có tính vào CPA không?'
  with patch('advisor_agent.pinned',side_effect=AssertionError('wrong credit cap')):self.assertIsNone(load(q,norm(q),{},self.root))
 def test_http_signed_fee_transition(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation
  from test_quality_routes import Request
  from types import SimpleNamespace
  from tuition import dimensions as original_dimensions
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='YELLOW')))
  add_conversation(s,lambda req:{'answer':'fallback','routing':{'risk_tier':'YELLOW'},'metadata':{}},Request,self.root)
  client=TestClient(s.app)
  def ask(q,t=None):return client.post('/api/advisor/chat',json={'question':q,'experience':'advisor','context_token':t}).json()
  def lookup(root,q):
   y,c,g,sub=original_dimensions(q);return dict(answer=f'CTĐT chuẩn QH-{c} năm {y}',year=y,path=f'{y}.md',sha256='a'*64,normalized_sha256='a'*64,table_kind='tuition_rate')
  with patch('advisor_typed_fees.lookup_tuition',side_effect=lookup),patch('advisor_grounded_answer.route',return_value=None):
   r=ask('Học phí chương trình chuẩn khóa 2023 năm học 2025-2026?');self.assertTrue(r['context_token']);self.assertIn('2025',r['answer'])
   r2=ask('Thế năm học 2024-2025 thì sao?',r['context_token']);self.assertIn('2024',r2['answer']);self.assertNotIn('2025',r2['answer'])
   r3=ask('Thế năm học 2024-2025 thì sao?',r['context_token']+'x');self.assertNotIn('CTĐT chuẩn QH-2023',r3['answer'])
