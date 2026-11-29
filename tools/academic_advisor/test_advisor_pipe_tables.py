import unittest
from advisor_pipe_tables import normalize_pipe_tables
from advisor_course_reference import read_rows
from advisor_curriculum_overview import summary,grouped_rows
from advisor_structured_corpus import sections
from advisor_knowledge_use import payload

class PipeTables(unittest.TestCase):
 def test_course_unframed(self):
  t='STT | Mã học phần | Học phần | Số tín chỉ | Mã học phần tiên quyết\n--- | --- | --- | --- | ---\n1 | UET.CS1058 | Cấu trúc dữ liệu | 3 | UET.COM1050'
  r=read_rows(t,False)[0];self.assertEqual((r['line'],r['credits'],r['prerequisite_codes']),(3,3,['UET.COM1050']))
  self.assertEqual(grouped_rows(t,False)[0][1]['code'],'UET.CS1058')
 def test_summary(self):
  t='# 1. Tóm tắt chương trình đào tạo\nSTT | Nội dung | Số TC\n--- | --- | ---\nI | Khối kiến thức chung | 21\nII | Khối kiến thức ngành | 114'
  self.assertIn(('block','Khối kiến thức ngành',114),summary(t))
 def test_generic_policy_table(self):
  t='STT | Đối tượng | Mức thu\n--- | --- | ---\n1 | Sinh viên chính quy | 1200000 đồng'
  rows=list(sections(t));self.assertTrue(any(k=='table_row' and '1200000 đồng' in v for _,v,k in rows),rows)
 def test_no_guess(self):
  for t in ('a | b | c\n1 | 2 | 3','STT | Mã học phần | Học phần | Số tín chỉ\n1 | UET.CS1058 | 3','STT | Mã học phần | Học phần | Số tín chỉ\n\n1 | UET.CS1058 | Cấu trúc dữ liệu | 3'):
   self.assertFalse(read_rows(t,False),t)
 def test_framed_unchanged(self):
  t='| STT | Nội dung | Số TC |\n| --- | --- | --- |\n| I | Khối kiến thức chung | 21 |';self.assertEqual(list(normalize_pipe_tables(t)),t.splitlines())
 def test_mixed_styles_no_guess(self):
  t='STT | Mã học phần | Học phần | Số tín chỉ\n1 | UET.CS1058 | Cấu trúc dữ liệu |\n2 | UET.CS1058 | Cấu trúc dữ liệu | 3';self.assertFalse(read_rows(t,False))
 def test_prompt_tasks(self):
  p=payload('Nên học gì?','',[]);s=p['messages'][0]['content'];self.assertIn('kết quả cần đạt',s);self.assertIn('cơ chế đúng',s);self.assertIn('Không khẳng định quy định',s)
