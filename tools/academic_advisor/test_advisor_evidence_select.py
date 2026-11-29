import unittest,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch,MagicMock
from advisor_structured_corpus import sections,get
from advisor_grounded_answer import Evidence,ranked,article_match,collect
from advisor_evidence_select import candidates,validate_selection,selection_payload,select_and_render,choose
from advisor_source_render import mapped_row, curriculum_summary
from reference_knowledge import ReferenceLibrary

class EvidenceSelection(unittest.TestCase):
 def ev(self,text,title='Điều kiện đăng ký',article=None,para=None):return Evidence(title,text,'fixture.md','a'*64,None,'pinned_edition' if article else 'archived_reference',article,para)
 def test_id_only_protocol(self):
  p=self.ev('Sinh viên không được đăng ký nếu chưa hoàn thành học phần tiên quyết.');opts=candidates('Điều kiện đăng ký học phần?', [p]);self.assertTrue(opts)
  payload=selection_payload('Điều kiện đăng ký học phần?',opts);self.assertEqual(payload['options']['num_predict'],96);self.assertEqual(set(payload['format']['properties']),{'ids'})
  self.assertEqual(validate_selection({'ids':['P1']},opts),opts)
  for obj in ({'ids':['P2']},{'ids':['P1'],'answer':'invented'},{'ids':[1]},{'ids':'P1'}):self.assertIsNone(validate_selection(obj,opts))
  http=MagicMock();http.open.return_value.__enter__.return_value.read.return_value=json.dumps({'done_reason':'stop','message':{'content':'{"ids":["P1"]}'}}).encode()
  with patch('advisor_evidence_select.urllib.request.build_opener',return_value=http):self.assertEqual(choose('Điều kiện đăng ký học phần?',opts,{}),opts)
  self.assertEqual(http.open.call_args.args[0].full_url,'http://127.0.0.1:11434/api/chat')
 def test_literal_and_freshness(self):
  p=self.ev('Sinh viên không được đăng ký nếu chưa hoàn thành học phần tiên quyết.')
  q='Điều kiện đăng ký học phần?'
  with patch('advisor_grounded_answer.still_valid',return_value=True):
   r,_=select_and_render(None,q,[p],{},lambda q,o,d:o);self.assertIn(p.text,r['answer']);self.assertFalse(r['metadata']['semantic_verified']);self.assertEqual(r['metadata']['answer_completeness'],'not_verified')
  with patch('advisor_grounded_answer.still_valid',return_value=False):self.assertIsNone(select_and_render(None,q,[p],{},lambda q,o,d:o))
  self.assertIsNone(select_and_render(None,q,[p],{},lambda *a:[(p,'được đăng ký')]))
 def test_no_personal_or_header(self):
  p=self.ev('Điều kiện đăng ký học phần','Điều kiện đăng ký học phần')
  self.assertFalse(candidates('Điều kiện đăng ký học phần?', [p]))
  self.assertIsNone(select_and_render(None,'Em có CPA 2,5, được đăng ký không?',[p],{},lambda *a:[]))
 def test_aligned_table(self):
  raw='**1. Tóm tắt chương trình đào tạo**\n**STT    Nội dung    Số TC**\n\n**I    Khối kiến thức đại cương    30**\n**II    Khối kiến thức chuyên ngành    80**\n**    Tổng    110**\n**2. Khung chương trình đào tạo**\nThông báo 1 2 3'
  rows=[t for h,t,k in sections(raw) if k in ('table_row','table_group')];self.assertEqual(len(rows),3);self.assertTrue(any('Tổng | 110' in t for t in rows));self.assertTrue(all('Số tín chỉ' in t for t in rows))
 def test_aux_header_credit_only(self):
  p=self.ev('| STT | Mã học phần | Học phần | Số tín chỉ | Số giờ | | | |\n| Lý thuyết | Thực hành | Bài tập | Tự học |\n| I | | Khối kiến thức đại cương | 30 | | | | |')
  self.assertIn('Số tín chỉ: 30',mapped_row(p));self.assertIsNone(mapped_row(self.ev(p.text.replace('30 | | |','30 | 45 | |'))))
 def test_full_alias_title(self):
  p=self.ev('Sinh viên đã học ít nhất hai học kỳ.', 'QĐ 3626 – Điều 26 – Học cùng lúc hai chương trình đào tạo',26,1)
  other=self.ev('Tổ chức đào tạo theo quy định.', 'QĐ 3626 – Điều 27 – Tổ chức hai chương trình đào tạo',27,1)
  self.assertEqual(article_match('Sinh viên muốn học đồng thời hai chương trình đào tạo cần điều kiện gì?', [p,other]),26)
 def test_same_rows_different_editions(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);ledger=root/'data/versioning/publication_holds.jsonl';ledger.parent.mkdir(parents=True);ledger.write_text('');cat=[]
   for y in (2025,2026):
    rel=f'data/raw/uet/markdown/curricula/mechatronics-engineering-QH-{y}.md';p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(f'# Tóm tắt chương trình đào tạo QH-{y}\n| STT | Nội dung | Số tín chỉ |\n|---|---|---|\n| I | Khối kiến thức đại cương | 30 |\n| | Tổng số tín chỉ | 135 |\n');cat.append({'content_path':rel,'program_identifier':'mechatronics-engineering','cohort_from':y,'cohort_to':y,'content_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
   cp=root/'data/raw/uet/curricula/catalog.json';cp.parent.mkdir(parents=True,exist_ok=True);cp.write_text(json.dumps({'records':cat}));lib=ReferenceLibrary(root);q='So sánh cấu trúc chương trình đào tạo Kỹ thuật cơ điện tử khóa 2025 và 2026?';items=collect(lib,q);self.assertEqual({min(p.chunk.years) for p in items}, {2025,2026});self.assertEqual(sum('135' in p.text for p in items),2);rows=curriculum_summary(lib,q,items);self.assertEqual(len(rows),4);self.assertEqual(sum('135' in t for p,t in rows),2)
if __name__=='__main__':unittest.main()
