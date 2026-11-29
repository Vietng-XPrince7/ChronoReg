import unittest
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path
from quality import norm
from whatif import simulate
from advisor_knowledge_use import classify
from advisor_curriculum_overview import query,route
from advisor_structured_corpus import curriculum_scope,scope_filter
from advisor_grounded_answer import qd_candidates
from advisor_course_reference import query as course_query
from test_advisor_curriculum_overview import rec,OFF

class ScopeDispatchV16(unittest.TestCase):
 def test_calculation_natural_syntax(self):
  for c,n,m,g in [(2.8,80,20,3.6),(3.1,90,15,3.8),(2,50,10,3)]:
   q=f'Giả sử CPA hiện tại {c} với {n} tín chỉ đã tích lũy. Nếu học thêm {m} tín chỉ hoàn toàn mới với GPA {g} thì CPA mới là bao nhiêu?'
   r=simulate(q);self.assertEqual(r['status'],'calculated');self.assertAlmostEqual(float(r['projected_cpa']),(c*n+g*m)/(n+m))
  self.assertEqual(simulate('Giả sử CPA 2,80; đã tích lũy 80 tín chỉ; học thêm 20 tín chỉ với GPA 3,60; GPA kỳ tới 3,00')['status'],'needs_inputs')
  self.assertIsNone(simulate('Giả sử CPA 2,80; học thêm 20 tín chỉ với GPA 3,60 có được học bổng không?'))
 def test_general_and_context(self):
  for q in ('Vì sao chỉ số accuracy đôi khi không đủ để đánh giá mô hình phân loại?','Precision và recall khác nhau thế nào?','Deadlock là gì?','Hồi quy là gì?'):
   self.assertEqual(classify(q,{}),'general',q)
  self.assertEqual(classify('Cho em một ví dụ khác dễ hiểu hơn.',{'kind':'general_knowledge','question':'Deadlock là gì?'}),'general')
  self.assertIsNone(classify('Cho em một ví dụ khác dễ hiểu hơn.',{}))
  self.assertIsNone(classify('Accuracy của bảng điểm cá nhân là gì?',{}))
 def test_curriculum_variants(self):
  for q,p,y in [('Ngành CNTT K69 học kiến thức chuyên ngành nào?','cntt',2024),('Khóa QH-2025 ngành Kỹ thuật máy tính có định hướng chuyên sâu nào?','ktmt',2025),('Ngành Hệ thống thông tin K70 có những định hướng nào?','httt',2025)]:
   self.assertEqual(query(q)[:2],(p,y));self.assertEqual(curriculum_scope(q)[:2],(True,{y}))
  self.assertEqual(course_query('Ngành Hệ thống thông tin QH-2025 có học phần UET.IS3279 không, tên và số tín chỉ là gì?'),('httt',2025,'UET.IS3279'))
  self.assertIsNone(course_query('Ngành Hệ thống thông tin QH-2025 có học phần UET.IS3279 không, tên và số tín chỉ và học phí là gì?'))
 def test_calendar_scope(self):
  def c(path,heading):return SimpleNamespace(path=path,years=(2024,),cohort_from=None,cohort_to=None,heading=heading,text='Năm học 2024-2025')
  f=scope_filter('Năm học 2024-2025 UET tổ chức học và thi học kỳ phụ vào thời gian nào?',{})
  self.assertFalse(f(c('data/raw/uet/markdown/2024/de_an_ts_2024.md','Tuyển sinh đại học')))
  self.assertTrue(f(c('data/raw/uet/markdown/2024/Ke_hoach_hoc_tap_2024.md','Học kỳ phụ')))
 def test_policy_separation(self):
  with patch('advisor_grounded_answer.read_articles',side_effect=AssertionError('unrelated instrument')):
   self.assertEqual(qd_candidates(Path('.'),'Ngành Hệ thống thông tin QH-2025 có học phần UET.IS3279 tên và số tín chỉ là gì?',[]),[])
 def test_direction_output(self):
  text=OFF.replace('|II.1.2||Tự chọn|3||||||','|II.1.2||Tự chọn|3||||||\n|||Định hướng Hệ thống nhúng|||||||')
  with patch('advisor_curriculum_overview.catalog',return_value={'records':[rec('new.md',2025,'ktmt')]}),patch('advisor_curriculum_overview.read_source',return_value=(text,'a'*64)):
   r,_=route(Path('.'),'Ngành Kỹ thuật máy tính QH-2025 có định hướng nào?',{});self.assertIn('Hệ thống nhúng',r['answer']);self.assertNotIn('PHI1006',r['answer'])
 def test_http_calculation_and_signed_year(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation
  from test_quality_routes import Request
  from quality_routes import response
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='YELLOW')))
  add_conversation(s,lambda req:{'answer':'fallback','routing':{'risk_tier':'YELLOW'},'metadata':{}},Request,Path('.'))
  client=TestClient(s.app)
  def ask(q,t=None):return client.post('/api/advisor/chat',json={'question':q,'experience':'advisor','context_token':t}).json()
  def admission(q,root):
   if 'Điểm chuẩn ngành' in q:return response(q,'admissions_history',['reference_search'],[]),{}
  with patch('admission_multiyear.route',side_effect=admission),patch('advisor_grounded_answer.route',return_value=None):
   r=ask('Giả sử CPA 2,80 với 80 tín chỉ. Nếu học thêm 20 tín chỉ với GPA 3,60 thì CPA mới là bao nhiêu?');self.assertIn('2,96',r['answer']);self.assertEqual(r['metadata']['interactive_model_calls'],0)
   r=ask('Điểm chuẩn ngành Kỹ thuật máy tính UET năm 2024?');self.assertTrue(r['context_token'])
   r2=ask('Còn năm 2025 thì sao?',r['context_token']);self.assertIn('Kỹ thuật máy tính UET năm 2025',r2['answer'])
   r3=ask('Còn năm 2025 thì sao?',r['context_token']+'x');self.assertNotIn('Kỹ thuật máy tính UET năm 2025',r3['answer'])
