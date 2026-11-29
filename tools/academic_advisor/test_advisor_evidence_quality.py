import unittest,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
from advisor_structured_corpus import sections,get,degree_label
from advisor_grounded_answer import Evidence,checked,collect
from reference_knowledge import ReferenceLibrary
from advisor_interactive_budget import CURRENT,Budget,limit_timeout,finish_public_synthesis
from time import monotonic

class EvidenceQuality(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
  self.put('data/versioning/publication_holds.jsonl','')
 def put(self,path,text):
  p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8');return p
 def search(self,q):
  lib=ReferenceLibrary(self.root);return get(lib).search(lib,q)[0]
 def test_legal_hierarchy(self):
  body='# Chương II\n**Điều 5. Học bổng**\n**_3. Học bổng cho sinh viên đại học hệ chính quy_**\n3.1. Đối tượng, tiêu chí\nSinh viên có kết quả học tập, rèn luyện đạt từ loại khá trở lên.\n**Điều 6. Học bổng khác**\nHọc bổng khác có quy định riêng cho các đối tượng khác nhau.'
  rows=list(sections(body));heading=next(h for h,t,k in rows if 'đạt từ loại khá' in t)
  self.assertIn('Điều 5',heading);self.assertIn('sinh viên đại học hệ chính quy',heading);self.assertIn('Đối tượng, tiêu chí',heading)
  self.assertNotIn('Điều 5',next(h for h,t,k in rows if 'quy định riêng' in t))
 def test_flattened_degree_scope(self):
  # Format matches flattened public PG archives; values are synthetic fixture data.
  body=('I. TUYỂN SINH BẬC THẠC SĨ Yêu cầu ngoại ngữ đạt trình độ bậc 3 trở lên. '+('Điều kiện dự tuyển thạc sĩ phải hoàn thành hồ sơ chuyên môn. '*18)+'II. TUYỂN SINH BẬC TIẾN SĨ Yêu cầu ngoại ngữ đạt trình độ bậc 4 trở lên. '+('Điều kiện dự tuyển tiến sĩ gồm công bố nghiên cứu khoa học. '*18))
  self.put('data/raw/uet/markdown/2026/Tuyen_sinh_sau_dai_hoc_2026.md',body)
  for degree,good,bad in [('thạc sĩ','bậc 3','bậc 4'),('tiến sĩ','bậc 4','bậc 3')]:
   rows=self.search(f'Điều kiện ngoại ngữ dự tuyển {degree} UET năm 2026 là gì?');self.assertTrue(rows);self.assertTrue(any(good in x.text for x in rows));self.assertFalse(any(bad in x.text for x in rows))
 def test_heading_not_evidence_and_wrong_family(self):
  self.put('data/raw/uet/markdown/2024/Quy_dinh_hoc_bong.md','# Học bổng khuyến khích học tập\n## Điều kiện xét học bổng khuyến khích học tập\nSinh viên được xét học bổng khi kết quả học tập và rèn luyện đạt loại khá trở lên.')
  self.put('data/raw/uet/markdown/2024/Tuyen_sinh_sau_dai_hoc.md','# Học bổng khuyến khích học tập\nĐiều kiện xét học bổng khuyến khích học tập dành cho học viên cao học được mô tả ở văn bản riêng.')
  rows=self.search('Điều kiện xét học bổng khuyến khích học tập năm 2024?');self.assertTrue(rows);self.assertTrue(all('sau_dai_hoc' not in x.path for x in rows));self.assertTrue(all('đạt loại khá' in x.text for x in rows))
 def test_table_body_program(self):
  self.put('data/raw/uet/markdown/2025/Dinh_muc_hoc_phi.md','# Học phí\n| Ngành | Học phí năm học |\n|---|---|\n| Khoa học máy tính | 30 triệu đồng |\n| Kỹ thuật máy tính | 40 triệu đồng |\n')
  rows=self.search('Mức học phí ngành Khoa học máy tính năm 2025 bao nhiêu?');self.assertTrue(rows);self.assertTrue(any('30 triệu' in x.text for x in rows));self.assertFalse(any('40 triệu' in x.text for x in rows))
 def test_reject_header_fragment_and_missing_value(self):
  ev=Evidence('Điều 4. Học phí','STT | Mã tuyển sinh | Ngành | Học phí năm học 2026','source.md','a'*64,None,'archived_reference')
  for answer in ('STT | Mã tuyển sinh | Ngành | Học phí năm học 2026','Điều 4. Học phí','Học phí theo ngành được quy định trong văn bản.'):
   d={};self.assertIsNone(checked({'claims':[{'id':'P1','text':answer,'quote':ev.text}],'missing':''},[ev],'Mức học phí ngành Khoa học máy tính bao nhiêu?',d));self.assertTrue(d)
 def test_reject_cross_degree(self):
  ev=Evidence('II. TUYỂN SINH BẬC TIẾN SĨ','Chứng chỉ ngoại ngữ đạt trình độ bậc 4 trở lên.','pg.md','b'*64,None,'archived_reference')
  d={};self.assertIsNone(checked({'claims':[{'id':'P1','text':ev.text,'quote':ev.text}],'missing':''},[ev],'Điều kiện ngoại ngữ dự tuyển thạc sĩ?',d));self.assertEqual(d['validation_reason'],'degree_scope')
 def test_explicit_qd_never_mixes_other_instrument(self):
  ev=Evidence('QĐ 3626 – Điều 12','Sinh viên có quyền đăng ký chuyển chương trình đào tạo theo điều kiện quy định.','pinned.md','b'*64,None,'pinned_edition',12,1)
  self.put('data/raw/uet/markdown/2024/quy_che.md','# Quy chế đào tạo\nTheo QĐ 3626, sinh viên chuyển chương trình đào tạo theo quy định khác.')
  with patch('advisor_grounded_answer.qd_candidates',return_value=[ev]):
   items=collect(ReferenceLibrary(self.root),'Theo QĐ 3626 sinh viên chuyển chương trình đào tạo cần điều kiện nào?')
  self.assertEqual(items,[ev])
 def test_suppression_is_public_request_local(self):
  now=monotonic();b=Budget(now,now+25);t=CURRENT.set(b)
  try:
   limit_timeout(25);finish_public_synthesis()
   with self.assertRaises(TimeoutError):limit_timeout(25)
   self.assertEqual(b.calls,1);self.assertFalse(b.exhausted)
  finally:CURRENT.reset(t)
  self.assertEqual(limit_timeout(7),7)
if __name__=='__main__':unittest.main()
