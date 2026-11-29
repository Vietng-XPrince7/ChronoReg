"""Source-driven expansion. Policy integration requires original pinned PDF.
Text-only fixture tests parsing and arithmetic without changing production trust gates.
"""
import hashlib,os,re,unittest
from pathlib import Path
from unittest.mock import patch
from adapter_uet_fields import route
from advisor_display import present
from regulation import TEXT,TEXT_SHA,PDF,PDF_SHA
ROOT=Path(os.environ.get('CHRONOREG_TEST_REPO',Path(__file__).resolve().parents[2]))

def text_fixture(root):
    raw=(root/TEXT).read_bytes();txt=raw.decode('utf-8-sig').replace('\r\n','\n');assert hashlib.sha256(txt.encode()).hexdigest()==TEXT_SHA
    marks=list(re.finditer(r'^[ \t]*Điều\s+(\d+)\.[ \t]+([^\n]+)',txt,re.M));assert [int(m[1]) for m in marks]==list(range(1,52))
    data={}
    for i,m in enumerate(marks):
        body=txt[m.end():marks[i+1].start() if i+1<len(marks) else len(txt)]
        body=re.sub(r'(?m)^[ \t]*\d{1,2}[ \t]*$','',body);data[int(m[1])]=(m[2],body)
    return data,hashlib.sha256(raw).hexdigest()

class Fields(unittest.TestCase):
    def check(self,q,part):
        r=route(ROOT,q,{});self.assertIsNotNone(r,q);self.assertIn(part,present(r[0])['answer'],q);return r[0]
    def test_units(self):
        self.check('Khoa nào phụ trách ngành công nghệ thông tin?','Khoa Công nghệ Thông tin')
        self.check('Khoa nào phụ trách ngành Công nghệ thông tin K70?','QH-2025')
        self.assertIsNone(route(ROOT,'Khoa nào phụ trách ngành Công nghệ thông tin K69?',{})) # old source omits field
    def test_inventory(self):
        r=self.check('Cho mình danh sách ngành có CTĐT khóa 2023 trong kho.','16 ngành/chương trình');self.assertEqual(len(r['metadata']['advisor_sources']),16)
        self.check('Liệt kê các ngành có chương trình đào tạo khóa 2025','QH-2025')
    def test_old_scholarship(self):
        r=self.check('Theo QĐ 4618, học bổng xét theo GPA hay CPA?','CPA toàn khóa');self.assertIn('/2024/',r['metadata']['source_path'])
        self.assertIsNone(route(ROOT,'Theo QĐ 9999 năm 2024 học bổng xét theo CPA hay GPA?',{}))
    def test_unknown_admission_scope(self):
        for q in ('Trường có ngành Vật lý thiên văn khóa 2024 không?','Trường có ngành Vật lý thiên văn K69 không?'):
            r=self.check(q,'năm 2024');self.assertIn('/2024/',r['metadata']['source_path'])
    def test_scope(self):
        self.check('Sinh viên ngành Kỹ thuật Robot cần đạt những chuẩn đầu ra nào?','khóa tuyển sinh nào')
        self.assertIsNone(route(ROOT,'Khoa nào phụ trách ngành CNTT MSSV 12345678?',{}))
        self.assertIsNone(route(ROOT,'Khoa nào phụ trách ngành CNTT HUTECH?',{}))
    def test_source_hold(self):
        with patch('advisor_evidence.fresh_ledger',return_value=[{'source_path':'data/raw/uet/markdown/2024/Quy_dinh_ve_hoc_bong_2024.md'}]):self.assertIsNone(route(ROOT,'Theo QĐ 4618, học bổng xét theo GPA hay CPA?',{}))
    def test_policy_fixture(self):
        with patch('regulation.read_articles',return_value=text_fixture(ROOT)):
            for q,a in [
                ('Giả sử chương trình đào tạo của mình có 136 tín chỉ và mình đã phải học lại 7 tín chỉ. Nếu CPA đủ loại giỏi và áp dụng QĐ 3626 thì có bị hạ hạng tốt nghiệp không?','5,15%'),
                ('Giả sử chương trình đào tạo có 140 tín chỉ, học lại 7 tín chỉ. Hạng Giỏi có bị hạ hạng tốt nghiệp không?','không vượt'),
                ('K69 có được học cùng lúc hai chương trình đào tạo không?','hai học kỳ'),
                ('Muốn đổi ngành ở UET, cần đáp ứng những gì?','2,50'),
                ('Có thể dùng công trình nghiên cứu khoa học thay một học phần không?','tự chọn có điều kiện'),
                ('Có bắt buộc học mọi môn tự chọn trong CTĐT không?','Không cần học tất cả'),
                ('Điểm D có được coi là qua môn không? Có bắt buộc phải học lại không?','4,0–4,9'),
                ('Sinh viên UET bị cảnh báo học tập trong những trường hợp nào?','1,20')]:
                with self.subTest(q=q):self.check(q,a)
            self.assertIsNone(route(ROOT,'K71 có được học cùng lúc hai chương trình đào tạo không?',{}))
            self.assertIsNone(route(ROOT,'Theo QĐ 9999 có thể học cùng lúc hai chương trình không?',{}))
            with patch('advisor_evidence.fresh_ledger',return_value=[{'doc_id':'quy-che-3626'}]):self.assertIsNone(route(ROOT,'K69 có được học cùng lúc hai chương trình đào tạo không?',{}))
    def test_pdf_pin(self):
        if not (ROOT/PDF).exists():
            self.assertIsNone(route(ROOT,'K69 có được học cùng lúc hai chương trình đào tạo không?',{}));return
        self.assertEqual(hashlib.sha256((ROOT/PDF).read_bytes()).hexdigest(),PDF_SHA)
        self.check('K69 có được học cùng lúc hai chương trình đào tạo không?','hai học kỳ')
if __name__=='__main__':unittest.main()
