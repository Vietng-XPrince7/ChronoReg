"""Generic source rendering/selection tests; synthetic values are not official facts."""
import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from advisor_grounded_answer import Evidence,article_match,ranked,checked
from advisor_source_render import mapped_row,direct_reference,supported_span
from advisor_structured_corpus import get
from reference_knowledge import ReferenceLibrary

class SourceRender(unittest.TestCase):
 def evidence(self,text,title='Điều 4. Điều kiện',article=None,clause=None):
  return Evidence(title,text,'source.md','a'*64,None,'pinned_edition' if article else 'archived_reference',article,clause)
 def test_reversal_and_subspan(self):
  p=self.evidence('Học phần không đạt yêu cầu thì không được công nhận. Học phần đủ điều kiện được xem xét công nhận.')
  self.assertFalse(supported_span('Học phần không đạt yêu cầu thì được công nhận.',p))
  self.assertFalse(supported_span('được công nhận',p))
  self.assertTrue(supported_span('Học phần không đạt yêu cầu thì không được công nhận.',p))
  self.assertIsNone(checked({'claims':[{'id':'P1','text':'Học phần không đạt yêu cầu thì được công nhận.','quote':p.text}],'missing':''},[p],'Học phần được công nhận khi nào?',strict=True))
 def test_table_preserves_columns(self):
  p=self.evidence('| Ngành | Học phí (triệu đồng/năm) | Ghi chú |\n| A | 33 | |')
  self.assertEqual(mapped_row(p),'Ngành: A; Học phí (triệu đồng/năm): 33')
  for t in ['| Ngành | |\n| A | 33 |','| Ngành | Học phí |\n| 33 |','| Ngành | Học phí |\n| Bậc |\n| A | 33 |','| Ngành | Học phí |\n| A | |']:
   self.assertIsNone(mapped_row(self.evidence(t)))
 def test_title_generic_not_article_match(self):
  p=self.evidence('Sinh viên chuyển cơ sở đào tạo theo quy định.', 'QĐ 3626 – Điều 10 – Liên kết đào tạo trong nước',10,1)
  self.assertIsNone(article_match('Chuyển cơ sở đào tạo cần bảo lưu điểm như thế nào?',[p]))
 def test_exact_article_and_no_model_invented_claim(self):
  p=self.evidence('Sinh viên phải nộp đơn và không được đăng ký nếu chưa đủ điều kiện.','QĐ 3626 – Điều 15 – Đăng ký học phần',15,1)
  q='Đăng ký học phần có những điều kiện nào?'
  self.assertEqual(article_match(q,[p]),15)
  with patch('advisor_grounded_answer.still_valid',return_value=True):
   r,ctx=direct_reference(None,q,[p],{})
  self.assertIn(p.text,r['answer']);self.assertFalse(r['metadata']['semantic_verified']);self.assertEqual(ctx['kind'],'grounded_public');self.assertEqual(r['metadata']['answer_completeness'],'not_verified')
  with patch('advisor_grounded_answer.still_valid',return_value=False):self.assertIsNone(direct_reference(None,q,[p],{}))
 def test_scope_admissions(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'data/versioning').mkdir(parents=True);(root/'data/versioning/publication_holds.jsonl').write_text('');folder=root/'data/raw/uet/markdown/2024';folder.mkdir(parents=True)
   (folder/'thong_bao_tuyen_sinh_chuong_trinh_uom_tao_tai_nam_2024.md').write_text('# Tuyển sinh\nThí sinh nộp minh chứng xét tuyển trực tiếp vào ngày 21/09/2024.',encoding='utf8')
   (folder/'huong_dan_nop_minh_chung_2024.md').write_text('# Nộp minh chứng\nThí sinh nộp minh chứng xét tuyển trực tuyến vào ngày 01/08/2024.',encoding='utf8')
   lib=ReferenceLibrary(root);q='Thí sinh nộp minh chứng xét tuyển năm 2024 bằng cách nào?';a=get(lib).search(lib,q)[0];self.assertTrue(a);self.assertTrue(all('uom_tao' not in c.path for c in a))
 def test_scope_scholarship(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'data/versioning').mkdir(parents=True);(root/'data/versioning/publication_holds.jsonl').write_text('');folder=root/'data/raw/uet/markdown/2024';folder.mkdir(parents=True)
   (folder/'Quy_dinh_hoc_bong_2024.md').write_text('# Học bổng\n## Điều 5. Học bổng khuyến khích học tập\n**1. Học bổng cho học sinh trường THPT chuyên**\nHọc sinh phải đạt loại giỏi mới được xét học bổng.\n**2. Học bổng cho sinh viên đại học hệ chính quy**\nSinh viên phải đạt loại khá mới được xét học bổng.\n',encoding='utf8')
   lib=ReferenceLibrary(root);a=get(lib).search(lib,'Điều kiện xét học bổng năm 2024?')[0];self.assertTrue(a);self.assertTrue(all('THPT chuyên' not in c.heading for c in a))
if __name__=='__main__':unittest.main()
