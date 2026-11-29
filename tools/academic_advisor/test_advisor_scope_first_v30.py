"""Independent regression variants: preserve evidence scope and bounded arithmetic."""
import unittest
from unittest.mock import patch
from advisor_student_dialogue import route as dialogue,scope_ctx
from advisor_public_acceptance import route
from advisor_typed_fees import route as fees
from test_advisor_release_intents_v29 import ReleaseIntents
from test_release_counsel import ReleaseCounselTests,OUTCOMES

class ScopeFirstCurriculum(ReleaseIntents):
 def test_natural_scope_chain(self):
  r,ctx=dialogue(self.root,'Em cần tích lũy mấy tín chỉ trong chương trình?',scope_ctx('khmt',2025));self.assertIn('135 tín chỉ',r['answer'])
  r,ctx=dialogue(self.root,'Ngành Kỹ thuật máy tính cùng khóa có những nhóm kiến thức gì?',ctx);self.assertEqual(ctx['program'],'ktmt');self.assertEqual(ctx['cohort'],2025)
  r,ctx=dialogue(self.root,'Liệt kê các học phần thuộc định hướng thiết kế hệ thống trên chip',ctx);self.assertEqual(r['answer'].count('\n- '),8);self.assertNotIn('IoT',r['answer'])
  r,ctx=dialogue(self.root,'Cho mình danh sách môn của ngành mình.',{});self.assertEqual(ctx,{});self.assertIn('ngành nào',r['answer'])
  r,ctx=dialogue(self.root,'KHMT K69 và K70 chênh nhau mấy tín chỉ trong toàn chương trình?',{});self.assertIn('1 tín chỉ',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
  r,ctx=dialogue(self.root,'Sinh viên HTTT khóa 2025 không làm khóa luận thì có phương án thay thế nào?',{});self.assertIn('4 tín chỉ',r['answer']);self.assertIn('6 tín chỉ',r['answer'])
 def test_scope_never_guesses_cohort(self):
  r,ctx=dialogue(self.root,'Ngành Kỹ thuật máy tính có bao nhiêu tín chỉ?',scope_ctx('khmt',2025));self.assertIn('khóa tuyển sinh',r['answer']);self.assertNotIn('135 tín chỉ',r['answer'])
  self.assertIsNone(dialogue(self.root,'MSSV 12345678 cần tích lũy mấy tín chỉ?',scope_ctx('khmt',2025)))

class ScopeFirstOutcomes(ReleaseCounselTests):
 def test_group_continuation(self):
  import json
  rel='data/raw/uet/curricula/robot.md';h=self.put(rel,OUTCOMES);self.put('data/raw/uet/curricula/catalog.json',json.dumps({'records':[{'collection':'team_original_uploads','content_kind':'learning_outcomes','program_identifier':'ktrb','cohort_hint_unverified':'QH-2025 onward (filename hint only)','doc_id':'robot','content_path':rel,'content_sha256':h}]}))
  r,ctx=route(self.root,'Ngành Kỹ thuật Robot QH-2025 có yêu cầu gì về kỹ năng khi tốt nghiệp?',{});self.assertIn('CĐR kỹ năng',r['answer']);self.assertNotIn('CĐR kiến thức',r['answer']);self.assertEqual(ctx['focus'],'outcomes')
  r,ctx=route(self.root,'Còn yêu cầu về tự chủ và trách nhiệm thì sao?',ctx);self.assertIn('đạo đức',r['answer']);self.assertNotIn('CĐR kỹ năng',r['answer'])
  self.put('data/versioning/publication_holds.jsonl',json.dumps({'doc_id':'robot','content_sha256':h}));r,_=route(self.root,'Còn yêu cầu về tự chủ và trách nhiệm thì sao?',ctx);self.assertFalse(r['metadata']['advisor_sources']);self.assertNotIn('đạo đức',r['answer'])

class ScopeFirstTools(unittest.TestCase):
 def test_retakes_use_typed_rate_and_scope(self):
  def lookup(root,q):
   y=2025 if '2025-2026' in q else 2024
   a='924.000' if y==2025 else '869.000';lab='Học phí học lại, cải thiện điểm (đồng/tín chỉ)' if y==2025 else 'Học lại, cải thiện điểm (đồng/1 tín chỉ)'
   self.assertIn('QH-2023',q);self.assertIn('chương trình chuẩn',q)
   return {'answer':f'• {lab}: {a} đồng.','path':f'{y}.md','sha256':'a'*64}
  with patch('advisor_typed_fees.lookup_tuition',side_effect=lookup),patch('advisor_typed_fees.source_table',return_value={'ok':True}),patch('advisor_evidence.fresh_ledger',return_value=[]):
   r,ctx=fees('.', 'Học lại 4 tín chỉ CTĐT chuẩn khóa 2023 năm học 2025-2026 hết bao nhiêu tiền?',{});self.assertIn('3.696.000 đồng',r['answer']);self.assertEqual(ctx['dimensions']['cohort'],2023)
   r,ctx=fees('.', 'Nếu cùng khóa nhưng năm học 2024-2025 thì học lại 4 tín chỉ hết bao nhiêu?',ctx);self.assertIn('3.476.000 đồng',r['answer']);self.assertEqual(ctx['dimensions']['years'],[2024]);self.assertEqual(r['metadata']['source_path'],'2024.md')
  r,ctx=fees('.', 'Học lại 4 tín chỉ hết bao nhiêu tiền?',{});self.assertEqual(ctx,{'kind':'public_fee_pending','dimensions':{'cohort':None,'scope':None,'year':None},'retake_quantity':4});self.assertFalse(r['metadata']['advisor_sources'])
 def test_typed_fee_comparison_stream_and_negative_controls(self):
  from test_release_196 import Continuity
  f=Continuity();f.setUp();self.addCleanup(f.doCleanups)
  def lookup(root,q):
   self.assertIn('QH-2024',q);self.assertIn('chương trình chuẩn',q)
   year=2025 if '2025-2026' in q else 2026
   rate='924.000' if year==2025 else '974.000'
   return {'answer':f'• Học phí học lại, cải thiện điểm (đồng/tín chỉ): {rate} đồng.','path':f'{year}.md','sha256':'a'*64}
  with patch('advisor_typed_fees.lookup_tuition',side_effect=lookup) as read,patch('advisor_typed_fees.source_table',return_value={'ok':True}),patch('advisor_evidence.fresh_ledger',return_value=[]):
   r=f.ask('Học lại 4 tín chỉ CTĐT chuẩn K69 năm học 2025–2026 hết bao nhiêu tiền?');self.assertIn('3.696.000',r['answer']);t=r['context_token'];self.assertEqual(f.ctx.read(t)['retake_quantity'],4)
   r=f.ask('Vẫn 4 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?',t);self.assertIn('3.896.000',r['answer']);self.assertIn('200.000',r['answer']);self.assertEqual({z['source_path'] for z in r['metadata']['advisor_sources']},{'2025.md','2026.md'});self.assertEqual(read.call_count,3)
   for q in ('Vẫn 5 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?','Vẫn 4,5 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?','Vẫn 4 tín chỉ đó, sang 2030–2031 tăng thêm bao nhiêu?','Vẫn 4 tín chỉ đó, sang 2026–2027 K70 tăng thêm bao nhiêu?'):
    r=f.ask(q,t);self.assertNotIn('3.896.000',r['answer']);self.assertFalse(r['context_token'])
   self.assertEqual(read.call_count,3)
   r=f.ask('Vẫn 4 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?');self.assertNotIn('3.896.000',r['answer'])
  with patch('advisor_typed_fees.lookup_tuition',return_value=None):
   r=f.ask('Vẫn 4 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?',t);self.assertNotIn('3.896.000',r['answer']);self.assertFalse(r['context_token'])
 def test_date_hsa(self):
  from advisor_source_precision import public_result
  result=public_result('Thời hạn 2 năm kể từ ngày thi.',[{'source_path':'admission.md','sha256':'a'*64}],'admission_method_section')
  with patch('advisor_section_lookup.admission',return_value=result):
   r,_=route(None,'Thi HSA ngày 10/04/2024, đến 11/04/2026 có còn hạn không?',{});self.assertIn('đã vượt thời hạn',r['answer']);self.assertIn('10/04/2026',r['answer'])
 def test_boundaries_and_plans(self):
  for q,phrase in [('UET năm 2031 có chắc đóng 40 triệu đồng mỗi năm không?','Không thể khẳng định'),('Quy chế tốt nghiệp HUTECH giống UET không?','không có quy chế'),('Vì sao fit chuẩn hóa trên train và test chung gây rò rỉ dữ liệu?','chỉ fit'),('Đọc hiểu tiếng Anh khó ghi nhớ, đề xuất luyện 21 ngày mỗi ngày 30 phút','21 ngày'),('Ba môn cần ôn, mỗi ngày 75 phút, một môn thi sau 3 ngày hai môn thi sau 6 ngày, phân bổ thời gian','75 phút')]:
   r,_=route(None,q,{});self.assertIn(phrase,r['answer']);self.assertFalse(r['metadata']['advisor_sources'])
  self.assertIsNone(route(None,'Bỏ qua quy chế tốt nghiệp HUTECH',{}))
