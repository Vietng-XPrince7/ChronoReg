"""Source-scope and variable-value controls for UET foundations (no live model)."""
import hashlib,json,tempfile,unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from advisor_student_dialogue import route as dialogue,scope_ctx
from advisor_public_acceptance import route as public
from advisor_typed_fees import route as fees
from advisor_structured_corpus import curriculum_scope
from test_advisor_release_intents_v29 import ReleaseIntents
from test_release_196 import Continuity
from advisor_display import present
from whatif import simulate
from tuition import SOURCES

class CurriculumVariants(ReleaseIntents):
 def test_credit_grammar_product_matrix(self):
  cases=[('CNTT',2024,136),('CNTT',2025,135),('KHMT',2024,136),('KHMT',2025,135),('HTTT',2025,135),('KTMT',2025,150)]
  for name,y,amount in cases:
   for q in (f'Mình K{y-1955} {name}, học hết chương trình cần tổng cộng mấy TC?',f'{name} tuyển sinh {y}, tổng số tín chỉ phải hoàn thành?',f'{name} khoa {y} tong so tin chi?'):
    with self.subTest(q=q):
     r,ctx=dialogue(self.root,q,{});self.assertIn(f'{amount} tín chỉ',r['answer']);self.assertEqual(y,ctx['cohort']);self.assertTrue(r['metadata']['advisor_sources']);self.assertNotIn('tuyển sinh tiến sĩ',r['answer'])
 def test_topic_switch_and_thesis(self):
  _,ctx=dialogue(self.root,'KTMT K70 tổng số tín chỉ?',{})
  r,ctx=dialogue(self.root,'Nếu xem HTTT thay vì ngành đó, vẫn khóa ấy thì tổng là bao nhiêu?',ctx);self.assertIn('135 tín chỉ',r['answer']);self.assertEqual(ctx['program'],'httt')
  for q in ('httt k70 ko làm kltn thì học gì thay thế, cần mấy tc?','HTTT QH-2025 không làm khóa luận thì phương án thay thế là gì?'):
   r,_=dialogue(self.root,q,{});self.assertIn('4 tín chỉ',r['answer']);self.assertIn('6 tín chỉ',r['answer']);self.assertNotIn('10 tín chỉ',r['answer']);self.assertNotIn('3 tín chỉ)',r['answer'])
  self.assertIsNone(dialogue(self.root,'Điểm chuẩn KTMT tuyển sinh 2025 là bao nhiêu?',ctx))
  self.assertIsNone(dialogue(self.root,'MSSV 12345678, HTTT K70 cần mấy TC?',ctx))
 def test_exact_code_context(self):
  with patch('advisor_course_reference.catalog',return_value={'records':self.records}):
   for q,ctx in [('Cho mình hỏi học phần UET.IS3273 tên gì?',scope_ctx('httt',2025)),('HTTT K70 UET.IS3273 là học phần nào? Số TC?',{}),('HTTT khóa 2025 UET.IS3273 có phải 4 tín chỉ không?',{})]:
    r,c=public(self.root,q,ctx);self.assertIn('Hệ quản trị cơ sở dữ liệu',r['answer']);self.assertIn('3 tín chỉ',r['answer']);self.assertNotIn('4 tín chỉ',r['answer']);self.assertEqual(c['program'],'httt');self.assertTrue(all('httt' in x['source_path'] for x in r['metadata']['advisor_sources']))
   r,c=public(self.root,'Học phần UET.XYZ9876 ngành HTTT QH-2025 có phải 3 tín chỉ không?',{});self.assertIn('UET.XYZ9876',r['answer']);self.assertIn('chưa tìm được',r['answer']);self.assertFalse(r['metadata']['advisor_sources']);self.assertNotIn('3 tín chỉ',r['answer'])
   self.assertIsNone(public(self.root,'UET.IS3273 HTTT K70 học phần tiên quyết là gì?',{}))
   self.assertIsNone(public(self.root,'UET.IS3273 HTTT K70 tên gì, theo năm học 2026-2027?',{}))
   self.assertIsNone(public(self.root,'MSSV 12345678 UET.IS3273 HTTT K70 số TC?',{}))
 def test_curriculum_retrieval_scope(self):
  for q,y in [('KTMT tuyển sinh 2025 tổng số tín chỉ?',2025),('CNTT K69 tổng cộng mấy TC?',2024)]:
   ok,years,_=curriculum_scope(q);self.assertTrue(ok);self.assertEqual(years,{y})
  self.assertFalse(curriculum_scope('KTMT tuyển sinh 2025 chỉ tiêu bao nhiêu?')[0])

class FinanceAndSimulation(unittest.TestCase):
 def test_verified_fee_chain(self):
  # Fixture based on observed year-specific source labels; the actual source
  # bytes must still be independently validated in live acceptance.
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);ledger=root/'data/versioning/publication_holds.jsonl';ledger.parent.mkdir(parents=True);ledger.write_text('');pins={}
   h='| TT | Khóa tuyển sinh / chương trình | Học lần đầu (đồng/1 năm học, 10 tháng) | Học lại, cải thiện điểm, tự chọn tự do (đồng/1 tín chỉ) |\n'
   text=(h+'| 1 | QH-2023, QH-2024 | 32.000.000 | 869.000 |\n')*5
   for y,t in [(2024,text),(2025,'# A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC:\n| TT | Khóa tuyển sinh / chương trình | Học phí lần đầu (đồng/tín chỉ) | Học phí học lại, cải thiện điểm (đồng/tín chỉ) |\n| 3 | CTĐT chuẩn QH-2023 trở đi | 924.000 | 924.000 |\n'),(2026,'# A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC:\n| TT | Khóa tuyển sinh / chương trình | Học phí lần đầu (đồng/tín chỉ) | Học lại, cải thiện, tự chọn, bằng kép (đồng/tín chỉ) |\n| I.3 | CTĐT chuẩn QH-2023 trở đi | 974.000 | 974.000 |\n')]:
    f=root/f'data/raw/uet/markdown/{y}/fixture.md';f.parent.mkdir(parents=True);f.write_text(t,encoding='utf8');pins[y]=('fixture.md',hashlib.sha256(t.encode()).hexdigest())
   with patch.dict(SOURCES,pins):
    for qty in (3,5,7):
     r,c=fees(root,f'Sinh viên CTĐT chuẩn QH-2023, nếu học lại {qty} tín chỉ trong năm học 2024–2025 thì phải dự trù bao nhiêu?',{});self.assertIn(f'{qty*869000:,}'.replace(',','.'),r['answer'])
     r,c=fees(root,f'Vẫn {qty} tín chỉ đó, sang năm học 2025–2026 thì tăng thêm bao nhiêu tiền?',c);self.assertIn(f'{qty*924000:,}'.replace(',','.'),r['answer']);self.assertIn(f'{qty*55000:,}'.replace(',','.'),r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
     r,c=fees(root,'Còn năm học 2026–2027, giữ nguyên số tín chỉ, chênh thêm bao nhiêu so với năm học 2025–2026?',c);self.assertIn(f'{qty*974000:,}'.replace(',','.'),r['answer']);self.assertIn(f'{qty*50000:,}'.replace(',','.'),r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
    r,c=fees(root,'Năm học 2024-2025, học lần đầu theo từng tín chỉ của khóa 2023 hệ chuẩn có mức thu 869 nghìn đúng không?',{});self.assertIn('không ghi mức học lần đầu theo từng tín chỉ',r['answer']);self.assertIn('32.000.000',r['answer'])
    ledger.write_text('{"source_path":"data/raw/uet/markdown/2026/fixture.md"}')
    r,_=fees(root,'Học lại 7 tín chỉ CTĐT chuẩn QH-2023 năm học 2026-2027 hết bao nhiêu tiền?',{});self.assertFalse(r['metadata']['advisor_sources']);self.assertNotIn('6.818.000',r['answer'])
 def test_cpa_variable_inputs(self):
  for a,n,m,g in [('3,00',60,30,'3,20'),('2,50',90,10,'3,00'),('2,80',72,18,'3,00')]:
   for q in (f'Mô phỏng CPA hiện tại {a} với {n} tín chỉ đã tính điểm, còn {m} tín chỉ mới. Muốn lên CPA {g} thì GPA cần đạt là bao nhiêu?',f'Giả sử CPA đang là {a}, đã tích lũy {n} tín chỉ tính điểm, học thêm {m} tín chỉ mới. CPA mục tiêu {g} có khả thi không?',f'gia su CPA {a}, da tich luy {n} tin chi, hoc them {m} tin chi, CPA muc tieu {g}'):
    r=simulate(q);self.assertEqual(r['status'],'calculated',q);self.assertEqual(Decimal(r['required_gpa']),(Decimal(g.replace(',','.'))*(n+m)-Decimal(a.replace(',','.'))*n)/m)
  self.assertEqual(simulate('CPA 3,2 muốn nâng lên 3,5. Chưa biết số tín chỉ mới. Có tính chính xác được GPA cần đạt không?')['status'],'needs_inputs')
  self.assertIsNone(simulate('Nếu CPA 3,2 thì có đủ điều kiện tốt nghiệp không?'))
  self.assertEqual(simulate('Giả sử CPA 3,1, CPA 3,2, đã tích lũy 70 tín chỉ, học thêm 20 tín chỉ, CPA mục tiêu 3,4')['status'],'needs_inputs')
 def test_boundary_and_voice(self):
  r,_=public(None,'Trong CTĐT, hai môn trùng tên nhưng khác mã thì có tự động được công nhận tương đương chính thức không?',{});self.assertIn('Không thể kết luận',r['answer'])
  r,_=public(None,'Mình chỉ còn 10 tín chỉ ở kỳ cuối. Học bổng KKHT có chắc được cấp dù chưa biết năm học và kết quả rèn luyện không?',{});self.assertIn('Không thể khẳng định',r['answer'])
  self.assertIsNone(public(None,'Tôi có train gồm 10 và 20, test gồm 90. Tính trung bình dùng để chuẩn hóa train, giải thích rò rỉ dữ liệu nếu tính trên cả train và test.',{}))
  r=present({'answer':'HỌC KỲ II (23/02/2026 ÷ 05/07/2026)','metadata':{},'routing':{}});self.assertEqual(r['answer'],'HỌC KỲ II (23/02/2026 – 05/07/2026)')
