import unittest
from types import SimpleNamespace
from unittest.mock import patch
from advisor_grounded_answer import Evidence
from advisor_evidence_focus import narrow,finalize_focus,focus_scores
from advisor_evidence_select import candidates,select_and_render

class EvidenceFocus(unittest.TestCase):
 def ev(self,text,title='Quy định',year=None,path='fixture.md'):
  return Evidence(title,text,path,'a'*64,None,'archived_reference',chunk=SimpleNamespace(years=[year]) if year else None)
 def test_specific_content_over_heading(self):
  q='Học bổng khuyến khích học tập: sinh viên học kỳ cuối cần tối thiểu bao nhiêu tín chỉ?'
  good=self.ev('Sinh viên học kỳ cuối được xét học bổng khi tích lũy số tín chỉ theo điều kiện riêng của học kỳ cuối.','Điều 7. Trình tự xét')
  bad=self.ev('Nguồn học bổng được bố trí từ nguồn kinh phí của trường trong mỗi học kỳ.','Học bổng khuyến khích học tập')
  rows=[(bad,bad.text),(good,good.text)]
  self.assertGreater(focus_scores(q,rows)[1],focus_scores(q,rows)[0]);self.assertEqual(narrow(q,rows)[0][0],good)
 def test_choose_all_is_bounded(self):
  q='Điều kiện đăng ký học phần thực hành là gì?'
  rows=[(self.ev('Học phần thực hành được đăng ký khi đáp ứng điều kiện của học phần '+str(i)), 'Học phần thực hành được đăng ký khi đáp ứng điều kiện của học phần '+str(i)) for i in range(8)]
  options=narrow(q,rows);self.assertLessEqual(len(options),6);self.assertLessEqual(len(finalize_focus(q,options,options)),4)
 def test_preserve_editions_without_forcing_missing(self):
  q='So sánh học phí năm 2024 và 2026 theo tín chỉ'
  a=self.ev('Học phí theo tín chỉ được quy định trong bảng của chương trình.',year=2024,path='a.md');b=self.ev(a.text,year=2026,path='b.md')
  rows=[(a,a.text),(b,b.text)];options=narrow(q,rows);self.assertEqual(len(options),2)
  self.assertEqual(len(finalize_focus(q,options,options)),2);self.assertEqual(len(finalize_focus(q,options,[options[0]])),1)
 def test_provenance_and_unchanged_negation(self):
  q='Điều kiện đăng ký học phần thực hành?';p=self.ev('Sinh viên không được đăng ký học phần thực hành nếu chưa hoàn thành học phần tiên quyết.')
  with patch('advisor_grounded_answer.still_valid',return_value=True):
   r,_=select_and_render(None,q,[p],{},lambda q,o,d:o);self.assertIn(p.text,r['answer']);self.assertFalse(r['metadata']['semantic_verified'])
 def test_no_overlap(self):
  p=self.ev('Đăng ký học phần thực hành sau khi hoàn thành học phần tiên quyết.','Học phí')
  self.assertEqual(narrow('Học phí ngành kỹ thuật viễn thông?',[(p,p.text)]),[])
 def test_new_subject_generalization(self):
  q='Khi nào nộp báo cáo thực tập và có yêu cầu chữ ký không?'
  a=self.ev('Báo cáo thực tập phải có chữ ký xác nhận của cán bộ hướng dẫn.');b=self.ev('Nộp báo cáo thực tập vào tuần cuối của kỳ thực tập.');c=self.ev('Kinh phí thực tập do đơn vị đào tạo bố trí.')
  rows=[(c,c.text),(a,a.text),(b,b.text)];o=narrow(q,rows)
  self.assertIn((a,a.text),o);self.assertIn((b,b.text),o);self.assertNotIn((c,c.text),o)
 def test_comparison_table_preserves_missing_cells_and_conflicts(self):
  from advisor_source_render import compact_curriculum_table,mapped_row
  a=self.ev('| STT | Nội dung | Số TC |\n| I | Khối kiến thức chung | 20 |',year=2025,path='a.md')
  b=self.ev('| STT | Nội dung | Số TC |\n| I | Khối kiến thức chung | 22 |',year=2026,path='b.md')
  c=self.ev('| STT | Nội dung | Số TC |\n| II | Khối kiến thức ngành | 80 |',year=2025,path='a.md')
  d=self.ev('| STT | Nội dung | Số TC |\n| I | Khối kiến thức chung | 21 |',year=2025,path='a.md')
  rows=[(x,mapped_row(x)) for x in (a,b,c)]
  table=compact_curriculum_table(rows);self.assertIn('20 [1] | 22 [2]',table);self.assertIn('80 [3] | Chưa xác minh',table)
  self.assertIsNone(compact_curriculum_table(rows+[(d,mapped_row(d))]))
if __name__=='__main__':unittest.main()
