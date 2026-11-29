import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
from decimal import Decimal
from advisor_interactive_scenarios import route,rank_state
from advisor_interactive_budget import interactive,limit_timeout,CURRENT,annotate
from advisor_quality_gate import finalize

C5='a) Xuất sắc: Điểm trung bình chung tích lũy từ 3,60 đến 4,00\nb) Giỏi: Điểm trung bình chung tích lũy từ 3,20 đến 3,59\nc) Khá: Điểm trung bình chung tích lũy từ 2,50 đến 3,19\nd) Trung bình: Điểm trung bình chung tích lũy từ 2,00 đến 2,49.'
C7='Những sinh viên có kết quả học tập toàn khóa đạt hạng xuất sắc hoặc giỏi, hạng tốt nghiệp sẽ bị hạ một hạng nếu bị kỷ luật từ mức cảnh cáo trở lên trong thời gian học hoặc khối lượng của các học phần phải học lại vượt quá 5% so với tổng số tín chỉ quy định cho toàn chương trình.'
C46='Tích lũy đủ số tín chỉ quy định trong chương trình đào tạo; Đạt trình độ ngoại ngữ quy định tại khoản 3, Điều 13 của Quy chế này; thời gian đào tạo; giáo dục thể chất.'
C21='Điểm học phần cũ bị hủy bỏ khi việc đăng ký học lại để cải thiện điểm được chấp nhận và sẽ được thay bằng điểm học phần để cải thiện điểm.'
def source(root,a,k):
    t={(47,5):C5,(47,7):C7,(46,1):C46,(21,5):C21}.get((a,k))
    return {'answer':t,'path':'fixture.md','sha256':'a'*64,'source_url':'https://example.invalid','articles':[{'article':a,'clause':k}]} if t else None

class Interactive(unittest.TestCase):
 def go(self,q,prior=None):
  with patch('advisor_interactive_scenarios.get',side_effect=source):
   r=route(Path('.'),q,prior or {})
   if r:return finalize(r[0],q),r[1]
 def test_credits(self):
  for count,total,pct,expected in [(2,130,'4,62','không vượt'),(3,120,'7,50','vượt'),(2,120,'5,00','không vượt')]:
   q=f'Trượt {count} môn, mỗi môn 3 tín chỉ, chương trình {total} tín thì có bị hạ bằng không?'
   r,c=self.go(q);self.assertIn(pct,r['answer']);self.assertIn(expected+' 5%',r['answer']);self.assertEqual(c['retake'],count*3)
 def test_continuation(self):
  ctx=rank_state('K69 muốn tốt nghiệp bằng xuất sắc','xuat sac')
  for q,expected in [('Nếu em có CPA 3,65 thì sao?','Xuất sắc'),('Nhưng em từng trượt một môn 3 tín chỉ.','3 tín chỉ giả định'),('Chương trình của em có 130 tín chỉ.','2,31%'),('Nếu học lại thêm một môn 4 tín chỉ nữa thì sao?','5,38%')]:
   r,ctx=self.go(q,ctx);self.assertIn(expected,r['answer']);self.assertEqual(ctx['cohort'],2024)
  self.assertIsNone(self.go('Nếu em có CPA 3,65 thì sao?'))
  self.assertIsNone(self.go('Chương trình của em có 130 tín chỉ.'))
  self.assertIsNone(self.go('K71 CPA 3,65 tốt nghiệp xuất sắc?',ctx))
  self.assertIsNone(self.go('Nếu học lại thêm một môn 4 tín chỉ nữa thì sao?'))
 def test_cpa_and_conditions(self):
  r,_=self.go('Em đang học năm 3, CPA 3,1 thì còn cơ hội tốt nghiệp bằng giỏi không?');self.assertIn('3,20',r['answer']);self.assertIn('tín chỉ còn lại',r['answer'])
  r,_=self.go('Em học cải thiện từ D+ lên B thì CPA thay đổi như thế nào?');self.assertIn('CPA mới =',r['answer'])
  r,_=self.go('Nếu học cải thiện nhưng điểm mới thấp hơn điểm cũ thì sao?');self.assertIn('CPA có thể giảm',r['answer'])
  r,_=self.go('Không đạt chuẩn ngoại ngữ nhưng đã học đủ tín chỉ thì có được cấp bằng không?');self.assertIn('Chưa đáp ứng',r['answer'])
 def test_held_and_switch(self):
  with patch('advisor_interactive_scenarios.get',return_value=None):self.assertIsNone(route(Path('.'),'Trượt 2 môn mỗi môn 3 tín chỉ chương trình 130 tín có bị hạ bằng không?',{}))
  self.assertIsNone(self.go('Học phí ngành CNTT năm 2026?',rank_state('K69','gioi')))
 def test_budget(self):
  @interactive
  def work(req):
   if req.experience!='advisor' or req.force_engine=='lora':return limit_timeout(180)
   self.assertLessEqual(limit_timeout(180),25)
   self.assertLessEqual(limit_timeout(100),25)
   with self.assertRaises(TimeoutError):limit_timeout(65)
   return annotate({})['metadata']
  a=work(SimpleNamespace(experience='advisor',force_engine='auto'));self.assertEqual(a['interactive_model_calls'],2);self.assertTrue(a['interactive_budget_exhausted']);self.assertIsNone(CURRENT.get())
  self.assertEqual(work(SimpleNamespace(experience='advisor',force_engine='lora')),180)
  self.assertEqual(work(SimpleNamespace(experience='research',force_engine='auto')),180)
 def test_api_and_stream(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation
  from stream_chat import install_stream
  from test_quality_routes import Request
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='GREEN')))
  add_conversation(s,lambda req:{'answer':'fallback','routing':{'risk_tier':'GREEN'},'metadata':{}},Request,Path('.'))
  h=next(r.endpoint for r in s.app.routes if r.path=='/api/advisor/chat');install_stream(s.app,h,interval=0)
  c=TestClient(s.app)
  def ask(q,t=None,engine='auto'):
   return c.post('/api/advisor/chat',json={'question':q,'experience':'advisor','context_token':t,'force_engine':engine}).json()
  def pin(root,q):
   import re
   a,k=map(int,re.search(r'Điều (\d+) khoản (\d+)',q).groups());return source(root,a,k)
  with patch('advisor_release_counsel.pinned',side_effect=pin),patch('advisor_interactive_scenarios.get',side_effect=source):
   a=ask('Muốn tốt nghiệp bằng xuất sắc thì cần những gì?');self.assertTrue(a['context_token']);self.assertEqual(a['metadata']['interactive_model_calls'],0)
   b=ask('Nếu em có CPA 3,65 thì sao?',a['context_token']);self.assertIn('Xuất sắc',b['answer'])
   self.assertNotIn('Xuất sắc',ask('Nếu em có CPA 3,65 thì sao?',a['context_token']+'x')['answer'])
   self.assertEqual(ask('Nếu em có CPA 3,65 thì sao?',a['context_token'],'lora')['answer'],'fallback')
 def test_workflows(self):
  from advisor_interactive_workflows import route as work
  roster={'class_short':'K69-DEMO','cohort':'QH-2024','semester':'2025.1','students':[{'student_id':'99000001','full_name':'Demo','gpa_semester':1.5,'owed_credits':4,'drl':60}]}
  r,_=work('Lập báo cáo tư vấn và thử tải xuống.',{},None,None,roster);self.assertIn('cả lớp hay',r['answer'])
  r,_=work('Lập báo cáo tư vấn cho cả lớp.',{},None,None,roster);self.assertTrue(r['metadata']['advisor_report']['draft']);self.assertNotIn('99000001',r['answer'])
  r,_=work('Lập phiếu tư vấn.',{},'99000001',None,roster);self.assertEqual(r['metadata']['advisor_report']['scope'],'individual_private')
  r,_=work('Phân tích hồ sơ một sinh viên được chọn.',{},None,None,roster);self.assertIn('chọn một sinh viên',r['answer'])
  r,_=work('Liệt kê sinh viên đủ điều kiện xét học bổng và giải thích.',{},None,None,roster);self.assertIn('kỳ xét',r['answer']);self.assertNotIn('99000001',r['answer'])
 def test_undated_scholarship(self):
  q='hoc bong gioi ma diem ren luyen kha thi dc k'
  with patch('advisor_quality_gate.scholarship_policy',return_value=({'answer':'Dạ cô, học bổng Giỏi cần rèn luyện Tốt. Căn cứ QĐ 1931.','metadata':{'engine_mode':'ADVISOR_EVIDENCE'},'routing':{'risk_tier':'GREEN'}},{})) as fn:
   r,_=self.go(q);self.assertIn('không đạt mức rèn luyện',r['answer']);self.assertIn('2026–2027',r['answer']);self.assertTrue(fn.call_args[0][1].endswith('2026-2027'))
   self.assertIsNone(self.go(q+' năm 2024'))
 def test_conduct_and_leave(self):
  r,_=self.go('Điểm rèn luyện thấp có ảnh hưởng đến bằng tốt nghiệp không?');self.assertIn('không nêu điểm rèn luyện thấp',r['answer'])
  c=source(Path('.'),46,1);c['answer']='Vì lý do cá nhân, thời gian nghỉ học tính vào thời gian tối đa được phép học. Các đối tượng tại điểm a, b, c không tính vào thời gian tối đa được phép học.'
  with patch('advisor_interactive_scenarios.get',return_value=c):
   r,_=route(Path('.'),'Sinh viên K69 được nghỉ học tối đa bao lâu?',{});self.assertIn('không nêu một thời hạn',r['answer'])
 def test_budget_time_remaining(self):
  from advisor_interactive_budget import Budget
  token=CURRENT.set(Budget(0,25))
  try:
   with patch('advisor_interactive_budget.time.monotonic',return_value=20):self.assertEqual(limit_timeout(100),5)
   with patch('advisor_interactive_budget.time.monotonic',return_value=25):
    with self.assertRaises(TimeoutError):limit_timeout(180)
  finally:CURRENT.reset(token)
