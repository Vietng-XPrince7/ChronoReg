import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from advisor_student_dialogue import route,scope_ctx
from advisor_curriculum_supplement import RECORDS
from test_advisor_curriculum_overview import OFF,rec
from test_advisor_dialogue_stream_v26 import DialogueStream
from advisor_curriculum_overview import grouped_rows
from whatif import simulate
from advisor_study_basics import route as basics
from advisor_section_lookup import admission
from test_advisor_scholarship_reference_v21 import ScholarshipReference
from advisor_scholarship_reference import route as scholarship

class ReleaseIntents(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name);l=self.root/'data/versioning/publication_holds.jsonl';l.parent.mkdir(parents=True);l.write_text('');self.records=[]
  for r in RECORDS:
   dest=self.root/r['content_path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(Path(r['content_path']).name and Path(__file__).with_name(Path(r['content_path']).name).read_bytes());self.records.append(r)
  for p in ('cntt','khmt'):
   for y in (2024,2025) if p=='cntt' else (2024,):
    rel=f'data/raw/uet/curricula/{p}{y}.md';dest=self.root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(OFF.replace('Tổng    135',f'Tổng    {136 if y==2024 else 135}').encode());r=rec(rel,y,p,y);r['content_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest();self.records.append(r)
  for path in ('advisor_curriculum_overview.catalog','advisor_curriculum_focused.catalog'):
   m=patch(path,return_value={'records':self.records});m.start();self.addCleanup(m.stop)
 def test_profile_and_variants(self):
  _,ctx=route(self.root,'Xin chào, mình là sinh viên CNTT K69.',{});
  for q,expected in [('Chương trình của mình cần bao nhiêu tín chỉ?','136 tín chỉ'),('Cho mình xem các nhóm kiến thức chính và một số môn tiêu biểu.','Một số học phần tiêu biểu'),('Còn khóa 2025 thì tổng số tín chỉ là bao nhiêu?','135 tín chỉ'),('Hai khóa khác nhau ra sao?','136')]:
   r,ctx=route(self.root,q,ctx);self.assertIn(expected,r['answer'],q);self.assertEqual(ctx['program'],'cntt');self.assertTrue(r['metadata']['advisor_sources'])
 def test_httt_and_career(self):
  _,ctx=route(self.root,'Mình là sinh viên ngành Hệ thống thông tin khóa 2025.',{})
  for q,expected in [('Tổng số tín chỉ của mình là bao nhiêu?','135 tín chỉ'),('Khóa luận tốt nghiệp và thực tập bao nhiêu tín chỉ?','10 tín chỉ'),('Nếu muốn làm kỹ sư dữ liệu thì nên học các môn gì?','tín chỉ')]:
   r,ctx=route(self.root,q,ctx);self.assertIn(expected,r['answer'],q);self.assertEqual(ctx['program'],'httt');self.assertTrue(all('httt' in s['source_path'] for s in r['metadata']['advisor_sources']))
 def test_explicit_and_missing_scope(self):
  r,_=route(self.root,'Ngành Kỹ thuật máy tính khóa 2025 có những môn nào thuộc hướng SoC?',{});self.assertIn('SoC',r['answer']);self.assertNotIn('IoT',r['answer']);self.assertEqual(r['answer'].count('\n- '),8)
  r,_=route(self.root,'So sánh tổng số tín chỉ ngành Khoa học máy tính giữa khóa 2024 và 2025.',{});self.assertIn('136',r['answer']);self.assertIn('135',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
  for q in ('Tổng số tín chỉ của mình là bao nhiêu?','Khóa luận tốt nghiệp và thực tập bao nhiêu tín chỉ?'):
   r,ctx=route(self.root,q,{});self.assertEqual(ctx,{'kind':'public_credit_clarification','program':None,'cohort':None} if q.startswith('Tổng số tín chỉ') else {});self.assertIn('ngành nào',r['answer']);self.assertFalse(r['metadata']['advisor_sources'])
  self.assertIsNone(route(self.root,'Học phí ngành CNTT khóa 2024 bao nhiêu tín chỉ?',scope_ctx('cntt',2024)))
  self.assertIsNone(route(self.root,'Tổng số tín chỉ của mình là bao nhiêu? Mã sinh viên 12345678',scope_ctx('cntt',2024)))
 def test_overview_does_not_capture_other_document_intents(self):
  # Specific document intents must reach their own verified readers, even
  # when the question resembles a generic curriculum overview request.
  for q in ('Chuẩn đầu ra của ngành Kỹ thuật Robot khóa QH-2025 gồm những gì?',
            'Chuẩn đầu ra của ngành CNTT khóa 2024 gồm những gì?',
            'PLO của ngành CNTT khóa 2024 gồm những gì?',
            'Mục tiêu đào tạo ngành CNTT khóa 2024 gồm những gì?',
            'Vị trí việc làm ngành CNTT khóa 2024 gồm những gì?'):
   for prior in ({},scope_ctx('httt',2025),scope_ctx('cntt',2024)):
    with self.subTest(question=q,prior=prior):self.assertIsNone(route(self.root,q,prior))
  r,_=route(self.root,'Chương trình đào tạo ngành CNTT khóa 2024 gồm những gì?',{})
  self.assertTrue(r['metadata']['advisor_sources']);self.assertIn('136',r['answer'])
 def test_calc_and_terms(self):
  self.assertEqual(simulate('Nếu CPA 2,9 với 90 tín chỉ tính điểm, còn 45 tín chỉ mới, cần GPA bao nhiêu để đạt CPA 3,2?')['required_gpa'],'3.8')
  r,_=basics(self.root,'Điểm trung bình học kỳ và điểm trung bình tích lũy khác nhau như thế nào?',{});self.assertIn('CPA',r['answer']);self.assertIn('3,4',r['answer'])
 def test_admission_use(self):
  t='2.2.2. Xét tuyển theo HSA áp dụng cho thí sinh có điểm thi còn thời hạn sử dụng 2 năm kể từ ngày thi và đạt ngưỡng đầu vào. 2.2.3. Xét tuyển theo SAT. 2.2.4. Chứng chỉ tiếng Anh.'
  with patch('advisor_section_lookup.read_source',return_value=(t,'a'*64)):
   r,_=admission(self.root,'Kết quả HSA thi năm 2024 có thể dùng xét tuyển UET năm 2026 không?');self.assertIn('2 năm kể từ ngày thi',r['answer'])
 def test_scope_source_hold(self):
  r=next(r for r in RECORDS if r['program_identifier']=='httt');(self.root/r['content_path']).write_bytes(b'changed');a,_=route(self.root,'Khóa luận tốt nghiệp và thực tập bao nhiêu tín chỉ?',scope_ctx('httt',2025));self.assertIn('chưa tìm được',a['answer']);self.assertFalse(a['metadata']['advisor_sources'])

class ScholarshipVariant(ScholarshipReference):
 def test_natural_read_only(self):
  q='Sinh viên học kỳ cuối chỉ còn khóa luận 10 tín chỉ thì có ngoại lệ khi xét học bổng KKHT theo quy định 2024 không?'
  r,_=scholarship(self.root,q,{},red=True);self.assertIn('15 tín chỉ',r['answer']);self.assertIsNone(scholarship(self.root,q+' xin đặc cách',{},red=True))
