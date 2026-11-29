"""Source-first retrieval regression; fixture values are not official UET facts."""
import json,tempfile,unittest,hashlib
from pathlib import Path
from advisor_structured_corpus import get,sections
from advisor_grounded_answer import Evidence,ranked,checked
from reference_knowledge import ReferenceLibrary
class SourceFirst(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.put('data/versioning/publication_holds.jsonl','')
 def put(self,p,t):
  p=self.root/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t,encoding='utf8');return p
 def search(self,q):
  lib=ReferenceLibrary(self.root);return get(lib).search(lib,q)[0]
 def test_research_student_degree_scope(self):
  self.put('data/raw/uet/markdown/2026/thong_tin_tuyen_sinh_2026.md','# Thông tin tuyển sinh\nThời gian đào tạo và yêu cầu công bố của chương trình đại học dành cho thí sinh.\n')
  self.put('data/raw/uet/markdown/2026/Tuyen_sinh_sau_dai_hoc_2026.md','# Thông tin tuyển sinh sau đại học\n## TUYỂN SINH BẬC TIẾN SĨ\nNghiên cứu sinh phải hoàn thành yêu cầu công bố trong thời gian đào tạo theo quy định.\n## TUYỂN SINH BẬC THẠC SĨ\nHọc viên phải hoàn thành thời gian đào tạo theo quy định.\n')
  a=self.search('Nghiên cứu sinh năm 2026 cần đáp ứng yêu cầu công bố nào?');self.assertTrue(a);self.assertTrue(all('sau_dai_hoc' in c.path and 'BẬC THẠC SĨ' not in c.heading for c in a))
 def test_cohort_specific_role(self):
  cat=[]
  for y,v in [(2019,125),(2025,133),(2026,140)]:
   rel=f'data/raw/uet/curricula/tuan_2022_2026/original/noi_dung_chuong_trinh_dao_tao_ktvt_{y}_trodi.md';p=self.put(rel,f'# Tóm tắt chương trình đào tạo\n| STT | Nội dung | Số tín chỉ |\n|---|---|---|\n| I | Khối kiến thức đại cương | 25 |\n| II | Khối kiến thức chuyên ngành | 80 |\n| | Tổng số tín chỉ | {v} |\n## Thông tin tuyển sinh\nChương trình đào tạo ngành kỹ thuật viễn thông tuyển sinh theo đề án.')
   cat.append({'content_path':rel,'program_identifier':'ktvt','content_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  self.put('data/raw/uet/curricula/catalog.json',json.dumps({'records':cat}));a=self.search('Cấu trúc chương trình đào tạo kỹ thuật viễn thông khóa 2026 gồm các khối kiến thức và tổng số tín chỉ?');self.assertTrue(a);self.assertTrue(all('2026_trodi' in c.path for c in a));self.assertTrue(any('140' in c.text for c in a));self.assertTrue('Tóm tắt' in a[0].heading)
 def test_article_group_not_unrelated_clauses(self):
  def e(a,k,t,b):return Evidence(f'QĐ 3626 – Điều {a}, khoản {k} – {t}',b,'p.md','a'*64,None,'pinned_edition',a,k)
  source=[e(10,1,'Đăng ký học phần','Sinh viên đăng ký học phần trước thời điểm bắt đầu học kỳ.'),e(10,2,'Đăng ký học phần','Sinh viên bị cảnh báo phải tuân thủ giới hạn đăng ký.'),e(11,1,'Công nhận tốt nghiệp','Sinh viên hoàn thành học phần theo quy định đăng ký và công nhận tốt nghiệp.')]
  a=ranked('Đăng ký học phần cần đáp ứng yêu cầu nào?',source,6);self.assertEqual([x.paragraph for x in a],[1,2]);self.assertEqual({x.article for x in a},{10})
 def test_date_heading_keeps_fact(self):
  a=list(sections('# Kế hoạch học tập\n## HỌC KỲ I (03/09/2025 \uf0b8 08/02/2026)\n## HỌC KỲ II (23/02/2026 ÷ 05/07/2026)\n'));facts=[(h,t) for h,t,k in a if k=='prose'];self.assertEqual(len(facts),2);self.assertNotIn('\uf0b8',str(facts));self.assertIn('03/09/2025',facts[0][1]);self.assertIn('05/07/2026',facts[1][1]);e=Evidence(facts[0][0],facts[0][1],'x.md','a'*64,None,'archived_reference');self.assertTrue(checked({'claims':[{'id':'P1','text':e.text,'quote':e.text}],'missing':''},[e],'Thời gian học kỳ I?'))
 def test_tuition_degree_and_role(self):
  self.put('data/raw/uet/markdown/2025/Quy_dinh_muc_thu_hoc_phi_2025.md','# Học phí\n## CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC\n| Ngành | Học phí |\n|---|---|\n| Ngành X | 30 triệu đồng |\n## CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC SAU ĐẠI HỌC\nHọc phí đào tạo tiến sĩ năm học 2025 theo định mức là 80 triệu đồng.')
  a=self.search('Mức thu học phí đại học năm học 2025-2026?');self.assertTrue(a);self.assertTrue(any('30 triệu' in c.text for c in a));self.assertFalse(any('80 triệu' in c.text for c in a))
 def test_hold_does_not_revive_source(self):
  p=self.put('data/raw/uet/markdown/2022/Dinh_muc_hoc_phi_2022.md','# Học phí\nHọc phí đào tạo ngành X theo năm học là 20 triệu đồng.');self.put('data/versioning/publication_holds.jsonl',json.dumps({'doc_id':'x','content_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_path':p.relative_to(self.root).as_posix()})+'\n');self.assertFalse(self.search('Mức học phí năm 2022?'))
if __name__=='__main__':unittest.main()
