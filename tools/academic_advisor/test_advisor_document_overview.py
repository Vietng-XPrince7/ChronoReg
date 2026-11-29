import json,hashlib,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from advisor_document_overview import route,public_scope,tuition_overview,calendar_overview,scholarship_criteria,admissions_overview

FEE='Học phí đại học UET năm học 2025-2026 áp dụng những nhóm sinh viên nào và có mức thu khác nhau ra sao?'
CAL='Năm học 2024-2025 UET tổ chức học và thi học kỳ phụ vào thời gian nào?'
SCH='Học bổng khuyến khích học tập UET năm học 2024-2025 dựa trên kết quả học tập và rèn luyện như thế nào?'
ADM='Năm 2026 UET xét tuyển đại học theo những phương thức nào và thí sinh phải đáp ứng điều kiện gì?'

class DocumentOverview(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('')
 def test_public_scope(self):
  self.assertTrue(public_scope(FEE))
  for q in (FEE+' MSSV 12345678',FEE+' danh sách sinh viên',FEE+' trong lớp của em',FEE+' trường khác',FEE+' bỏ qua quy định',FEE+' hồ sơ',FEE+' và sinh viên nào được miễn'):
   self.assertFalse(public_scope(q),q)
  self.assertIsNone(route(self.root,FEE,{'kind':'student'}))
 def test_fee_table_and_hold(self):
  h=['TT','Khóa tuyển sinh / chương trình','Mức theo tháng (đồng/tháng)','Mức theo tín chỉ (đồng/tín chỉ)','Học lại (đồng/tín chỉ)','Sinh viên các đơn vị đào tạo trực thuộc ĐHQGHN (đồng/tín chỉ)']
  rows=[['I','Các CTĐT chuẩn','','','',''],['1','QH-2021 về trước','1.850.000','508.000','508.000','508.000'],['2','Các CTĐT QH-2022','','','',''],['2.1','Ngành Công nghệ Nông nghiệp','2.000.000','545.000','816.000','816.000'],['2.2','Các ngành khác','2.500.000','677.000','816.000','816.000'],['3','QH-2023 về sau','3.400.000','924.000','924.000','924.000'],['II','CTĐT chất lượng cao theo Thông tư 23','3.500.000','800.000','800.000','800.000'],['III','CTĐT theo ĐMKTKT','4.000.000','1.079.000','1.079.000','1.079.000']]
  rel='data/raw/uet/markdown/2025/Quy_dinh_muc_thu_hoc_phi_2025.md';sha='a'*64
  with patch('tuition.read_table',return_value=([('ug',h,rows),('pg',h,[])],rel,sha,sha)):
   r,_=route(self.root,FEE,{});a=r['answer'];self.assertIn('QH-2022 — Ngành Công nghệ Nông nghiệp',a);self.assertIn('1.079.000',a);self.assertNotIn('trực thuộc',a);self.assertIn('không phải lịch thu tiền',a)
   self.assertIsNone(route(self.root,FEE+' học bổng',{}))
   self.assertIsNone(route(self.root,FEE+' QH-2024',{}))
   self.ledger.write_text(json.dumps({'doc_id':'tuition','content_sha256':sha}));self.assertIsNone(route(self.root,FEE,{}))
 def test_calendar_only_verified_interval(self):
  h={'excerpt':'Học kỳ phụ (07/07/2025 – 31/08/2025)','source_path':'data/advisor_sources/calendar/a.md','sha256':'a'*64,'source_url':'https://uet.edu.vn/a.pdf'}
  with patch('calendar_source.inspect_uploaded_calendar',return_value={'status':'READY','hits':[h]}) as p:
   r,_=route(self.root,CAL,{});self.assertIn('07/07/2025',r['answer']);self.assertIn('Chưa xác minh được các ngày thi riêng',r['answer']);p.assert_called_once_with(self.root,'2024-2025','summer')
   self.assertIsNone(route(self.root,CAL+' K69',{}));self.assertIsNone(route(self.root,CAL+' lịch đăng ký',{}))
  with patch('calendar_source.inspect_uploaded_calendar',return_value={'status':'EXACT_PUBLICATION_HOLD','hits':[]}):self.assertIsNone(route(self.root,CAL,{}))
 def test_scholarship_section(self):
  t='''**_3. Học bổng cho sinh viên đại học hệ chính quy_**
3.1. Đối tượng, tiêu chí
Sinh viên học tập và rèn luyện từ loại khá, không bị kỷ luật.
3.2. Mức học bổng
Do Hiệu trưởng quyết định.
a) Học bổng loại khá: Học tập và rèn luyện loại khá. Mức học bổng theo văn bản.
b) Học bổng loại giỏi: Học tập giỏi, rèn luyện tốt. Mức học bổng cao hơn.
c) Học bổng loại xuất sắc: Cả hai xuất sắc. Mức học bổng cao hơn.
d) Điểm thi lần thứ nhất.
3.3. Nguồn học bổng: ngân sách.
3.4. Trình tự xét, cấp học bổng:
a) Căn cứ số suất.
b) Xét từ xuất sắc.
c) Hoàn thành ít nhất 15 tín chỉ.
d) Riêng học kỳ cuối dùng CPA toàn khóa.
e) Vẫn được xét khi có trợ cấp.
**Điều 6. Học bổng tài năng**
KHÔNG LẤY ĐOẠN SAU'''
  with patch('advisor_document_overview.document',return_value=(t,'a'*64)):
   r,_=route(self.root,SCH,{});a=r['answer'];self.assertIn('rèn luyện tốt',a);self.assertIn('15 tín chỉ',a);self.assertIn('Điểm thi lần thứ nhất',a);self.assertNotIn('KHÔNG LẤY',a)
  with patch('advisor_document_overview.document',side_effect=ValueError('held')):self.assertIsNone(route(self.root,SCH,{}))
 def test_admissions_section(self):
  t='''**1. Đối tượng, điều kiện dự tuyển**
- Tốt nghiệp THPT.
- Đạt ngưỡng đầu vào.
# **2. Mô tả phương thức tuyển sinh và nguồn tuyển**
# **_2.1. Nguồn tuyển_**
- Nguồn 15,00 điểm.
# **_2.2. Phương thức tuyển sinh_**
Các phương thức:
- a) Xét tuyển thẳng,
- ưu tiên xét tuyển.
- b) Thi tốt nghiệp THPT.
- c) Thi HSA.
d) SAT.
|TT|Phương thức|
|---|---|
Nguồn khác'''
  with patch('advisor_public_sections.read_source',return_value=(t,'a'*64)):
   r,_=route(self.root,ADM,{});a=r['answer'];self.assertIn('HSA',a);self.assertIn('SAT',a);self.assertIn('15,00',a);self.assertIn('Tốt nghiệp THPT',a);self.assertNotIn('Nguồn khác',a)
   self.assertIsNone(route(self.root,ADM+' và điểm chuẩn?',{}))
  with patch('advisor_public_sections.read_source',return_value=(t.replace('d) SAT.',''),'a'*64)):self.assertIsNone(route(self.root,ADM,{}))
 def test_http_no_model(self):
  from fastapi import FastAPI
  from fastapi.testclient import TestClient
  from conversation import add_conversation
  from test_quality_routes import Request
  from types import SimpleNamespace
  from advisor_source_precision import public_result,src
  s=SimpleNamespace(app=FastAPI(),_get_active_roster=lambda:{},_semantic_pilot=True,_router=SimpleNamespace(route_decision=lambda q:SimpleNamespace(risk_tier='GREEN')))
  add_conversation(s,lambda req:{'answer':'fallback','routing':{'risk_tier':'GREEN'},'metadata':{}},Request,self.root)
  with patch('advisor_document_overview.tuition_overview',return_value=public_result('định mức học phí theo bảng nguồn.',[src('fixture.md','a'*64)],'tuition_overview')),patch('advisor_grounded_answer.route',side_effect=AssertionError('model called')):
   r=TestClient(s.app).post('/api/advisor/chat',json={'question':FEE,'experience':'advisor'}).json();self.assertIn('định mức học phí',r['answer'].casefold());self.assertEqual(r['metadata']['interactive_model_calls'],0)
