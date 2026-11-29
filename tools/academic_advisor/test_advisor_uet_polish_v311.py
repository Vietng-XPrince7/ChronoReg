"""Generalization and display controls with explicit conflict and source checks."""
import unittest,re,hashlib
from pathlib import Path
from unittest.mock import patch
from advisor_student_dialogue import route as dialogue, LABELS
from advisor_source_precision import PROGRAMS
from advisor_public_acceptance import route as public
from advisor_source_quality import repair_words
from test_advisor_release_intents_v29 import ReleaseIntents,rec,OFF
from test_advisor_scholarship_reference_v21 import ScholarshipReference
from test_advisor_document_depth_v18 import DocumentDepth
from advisor_public_sections import PG,PINS,gitblob
from advisor_document_overview import route as docs
from advisor_scholarship_reference import route as scholarship

class ScopePolish(ReleaseIntents):
 def test_target_not_self_description(self):
  for q,expected,p,y in [('Mình học CNTT K69 nhưng muốn xem ngành KTMT K70, tổng tín chỉ của ngành KTMT là bao nhiêu?',150,'ktmt',2025),('Em học KTMT K70 nhưng muốn tra cứu CNTT K69 tổng số tín chỉ?',136,'cntt',2024),('Tôi là sinh viên CNTT K69 nhưng tôi muốn tìm hiểu HTTT K70 tổng số tín chỉ?',135,'httt',2025)]:
   r,ctx=dialogue(self.root,q,{});self.assertIn(f'{expected} tín chỉ',r['answer']);self.assertEqual((ctx['program'],ctx['cohort']),(p,y))
  for q in ('Mình học CNTT K69 nhưng muốn xem ngành KTMT K70, so sánh tổng tín chỉ?', 'Mình học CNTT K69 nhưng muốn xem KTMT K70 hay là HTTT K70, tổng số tín chỉ?', 'Mình học CNTT K69 nhưng không muốn xem KTMT K70 tổng số tín chỉ?', 'MSSV 12345678. Mình học CNTT K69 nhưng muốn xem KTMT K70 tổng số tín chỉ?'):
   self.assertIsNone(dialogue(self.root,q,{}),q)
 def test_conflicts_keep_all_sources(self):
  rel='data/raw/uet/curricula/cntt2024_other.md';path=self.root/rel;path.write_bytes(OFF.replace('Tổng    135','Tổng    137').encode());r=rec(rel,2024,'cntt',2024);r['content_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();self.records.append(r)
  result,ctx=dialogue(self.root,'CNTT K69 tổng số tín chỉ?',{});a=result['answer'];self.assertIn('136 tín chỉ',a);self.assertIn('137 tín chỉ',a);self.assertIn('khác nhau',a);self.assertIn('chưa thể khẳng định',a);self.assertEqual(len(result['metadata']['advisor_sources']),2);self.assertLess(len(a),500)
 def test_course_direct_and_source(self):
  with patch('advisor_course_reference.catalog',return_value={'records':self.records}):
   r,_=public(self.root,'HTTT K70 UET.IS3273 tên và số TC?',{});a=r['answer'];self.assertIn('Hệ quản trị cơ sở dữ liệu',a);self.assertIn('3 tín chỉ',a);self.assertIn('Hệ thống thông tin',a);self.assertLess(len(a),250);self.assertTrue(r['metadata']['advisor_sources'])

class ScholarshipPolish(ScholarshipReference):
 def test_conduct_variants_and_hold(self):
  for q in ('Học kỳ cuối theo QĐ học bổng 2024, điểm rèn luyện xét theo kỳ hay toàn khóa?', 'Theo quyết định học bổng năm 2024, kỳ cuối xét kết quả rèn luyện toàn khóa hay từng kỳ?'):
   r,_=scholarship(self.root,q,{});self.assertIn('theo toàn khóa',r['answer']);self.assertIn('điểm d khoản 3.4',r['answer']);self.assertNotIn('15 tín chỉ',r['answer']);self.assertTrue(r['metadata']['advisor_sources'])
  self.assertIsNone(scholarship(self.root,q,{},red=True));self.assertIsNone(scholarship(self.root,q.replace('2024','2026'),{}))

class DocumentsPolish(DocumentDepth):
 def test_doctor_admission_paraphrase(self):
  with patch.dict(PINS,{PG:gitblob(self.pg.read_bytes())}):
   r,_=docs(self.root,'Năm 2026 UET xét tuyển tiến sĩ yêu cầu gì về trình độ và ngoại ngữ?',{});self.assertIn('hạng Giỏi',r['answer']);self.assertIn('Bậc 4',r['answer']);self.assertNotIn('Bậc 3',r['answer'])
 def test_summer_direct(self):
  h={'excerpt':'Học kỳ phụ (06/07/2026 – 31/08/2026)','source_path':'data/advisor_sources/calendar/a.md','sha256':'a'*64,'source_url':'https://uet.edu.vn/a.pdf'}
  with patch('calendar_source.inspect_uploaded_calendar',return_value={'status':'READY','hits':[h]}) as probe:
   r,_=docs(self.root,'Theo kế hoạch năm học 2025-2026, UET có học kỳ phụ không, diễn ra khi nào?',{});self.assertIn('06/07/2026',r['answer']);self.assertNotIn('Học kỳ I ',r['answer']);probe.assert_called_once_with(self.root,'2025-2026','summer')

class Voice(unittest.TestCase):
 def test_program_names(self):
  from quality import norm
  self.assertEqual(set(LABELS),set(PROGRAMS))
  for p,v in LABELS.items():self.assertIn(norm(v),PROGRAMS[p]);self.assertNotEqual(v,norm(v).capitalize())
 def test_repairs(self):
  self.assertEqual(repair_words('English for S pecific P urpose; Vât lý; UET.CS2043; 3 tín chỉ'),'English for Specific Purpose; Vật lý; UET.CS2043; 3 tín chỉ')
