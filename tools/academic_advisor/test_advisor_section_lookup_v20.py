import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from advisor_section_lookup import route,public,ADM,PG
from advisor_grounded_answer import Evidence
from advisor_curriculum_overview import direction_matches,grouped_rows,query,render
from test_advisor_curriculum_overview import rec

class SectionLookup(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);p=self.root/'data/versioning/publication_holds.jsonl';p.parent.mkdir(parents=True);p.write_text('')
 def test_qd_full_relevant_clauses(self):
  p=lambda a,k,t:Evidence(f'Điều {a} khoản {k}',t,'qd.md','a'*64,'https://uet.edu.vn/','pinned_edition',a,k)
  items=[p(21,1,'Giới hạn tải học'),p(21,2,'Đăng ký học tại đơn vị khác; tự chọn tự do không tính CPA.'),p(23,2,'Hai tuần kỳ chính, một tuần kỳ phụ.'),p(23,3,'Viết đơn và đợi giấy báo.')]
  with patch('advisor_section_lookup.qd_candidates',return_value=items):
   r,_=route(self.root,'Sinh viên khóa 2024 đăng ký môn tự chọn tự do, điểm có tính vào CPA không?',{});self.assertIn('không tính CPA',r['answer']);self.assertNotIn('Giới hạn tải',r['answer'])
   r,_=route(self.root,'Rút học phần giữa học kỳ chính và học kỳ phụ cần làm gì?',{});self.assertIn('đợi giấy báo',r['answer']);self.assertIn('Hai tuần',r['answer']);self.assertNotIn('không tính CPA',r['answer'])
  with patch('advisor_section_lookup.qd_candidates',return_value=items[:-1]):self.assertIsNone(route(self.root,'Rút học phần học kỳ chính cần làm gì?',{}))
 def test_method_scope(self):
  source='''**_2.2.2. Xét tuyển theo HSA_** áp dụng cho thí sinh có điểm thi HSA còn thời hạn sử dụng 2 năm kể từ ngày thi và đạt ngưỡng đầu vào. **_2.2.3. Xét tuyển theo SAT_** áp dụng cho thí sinh có điểm thi SAT còn thời hạn sử dụng 2 năm kể từ ngày thi và đạt ngưỡng đầu vào.
**_2.2.4. Thí sinh được dùng chứng chỉ tiếng Anh quốc tế IELTS/TOEFL iBT_** quy đổi thành điểm môn tiếng Anh hoặc cộng điểm khuyến khích.
**Bảng quy đổi điểm**
|a|b|
# Ghi chú:
- Chứng chỉ tiếng Anh phải đủ 4 kỹ năng và còn hạn.
2.2.5. Xét tuyển diện dự bị đại học'''
  with patch('advisor_section_lookup.read_source',return_value=(source,'a'*64)):
   r,_=route(self.root,'Em có HSA thi năm 2024, dự định xét tuyển UET năm 2026. Cần kiểm tra điều gì về thời hạn sử dụng kết quả?',{});self.assertIn('2 năm kể từ ngày thi',r['answer']);self.assertNotIn('SAT',r['answer'])
   r,_=route(self.root,'Chứng chỉ tiếng Anh quốc tế có thể dùng vào việc gì khi xét tuyển đại học UET năm 2026?',{});self.assertIn('cộng điểm khuyến khích',r['answer']);self.assertNotIn('Xét tuyển theo HSA',r['answer'])
   self.assertIsNone(route(self.root,'HSA xét tuyển UET năm 2025 cần điều kiện gì?',{}))
   self.assertIsNone(route(self.root,'HSA xét tuyển UET năm 2026 và mã sinh viên 12345678 cần điều kiện gì?',{}))
 def test_pg_scoring(self):
  text='I. TUYỂN SINH BẬC THẠC SĨ 3. Xét tuyển Quy trình xét tuyển gồm 2 phần: Đánh giá hồ sơ (thang điểm 20) và Phỏng vấn thí sinh (thang điểm 80). Tổng điểm 100. 3.1. Đánh giá hồ sơ Tiêu chí. Người đạt yêu cầu xét tuyển phải có tổng điểm dự thi đạt từ 50/100 và điểm phỏng vấn kiến thức đạt từ 30/60. II. TUYỂN SINH BẬC TIẾN SĨ KHÔNG LẤY'
  q='UET tuyển sinh thạc sĩ năm 2026 đánh giá hồ sơ và phỏng vấn theo thang điểm như thế nào?'
  with patch('advisor_section_lookup.read_source',return_value=(text,'a'*64)):
   r,_=route(self.root,q,{});self.assertIn('50/100',r['answer']);self.assertIn('80',r['answer']);self.assertNotIn('KHÔNG LẤY',r['answer']);self.assertIsNone(route(self.root,q+' của em',{}));self.assertIsNone(route(self.root,q,{'kind':'student'}))
  with patch('advisor_section_lookup.read_source',side_effect=ValueError('held')):self.assertIsNone(route(self.root,q,{}))
 def test_named_directions_real_supplement(self):
  t=Path(__file__).with_name('supplement_curriculum_ktmt_QH-2025-plus.md').read_text();rows=grouped_rows(t,True)
  for name in ('SoC','IoT'):
   q=f'Trong chương trình Kỹ thuật máy tính khóa 2025, các học phần thuộc hướng {name} là gì?';self.assertIsNotNone(query(q));matched=direction_matches(q,rows);self.assertTrue(matched);self.assertTrue(all(name.lower() in g.lower() for g,v in matched))
   with patch('advisor_curriculum_overview.catalog',return_value={'records':[rec('source.md',2025,'ktmt')]}),patch('advisor_curriculum_overview.read_source',return_value=(t,'a'*64)):
    r,_=render(self.root,q);self.assertIn(matched[0][1]['code'],r['answer']);self.assertNotIn('Một số học phần tiêu biểu',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),1)
  self.assertEqual(direction_matches('Các học phần thuộc hướng không tồn tại',rows),[])
