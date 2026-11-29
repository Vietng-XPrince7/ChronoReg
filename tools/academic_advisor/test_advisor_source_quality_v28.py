import unittest
from advisor_source_quality import section_label,section_depth,date_separator
from advisor_course_reference import cells,read_rows
from advisor_curriculum_overview import grouped_rows
from audit_source_quality_v28 import triage

H='|STT|Mã học phần|Học phần|Số tín chỉ|Lý thuyết|Thực hành|Tự học|Mã học phần tiên quyết|'
class SourceQualityV28(unittest.TestCase):
    def test_split_heading_words(self):
        for raw,expected in [('|II|Khối kiến th|ức theo lĩnh vực|19|||||','Khối kiến thức theo lĩnh vực'),('|V.1|Các học phầ|n bắt buộc|19|||||','Các học phần bắt buộc'),('|V.2.4|Nhóm các h|ọc phần về Tương tác người-máy||||||','Nhóm các học phần về Tương tác người-máy'),('|V.3|Khối kiến t|hức bổ trợ|6|||||','Khối kiến thức bổ trợ'),('|V.4|Khóa luận tố|t nghiệp|07|||||','Khóa luận tốt nghiệp')]:
            with self.subTest(raw=raw):self.assertEqual(section_label(cells(raw)),expected)
    def test_multiline_headings(self):
        for raw,expected in [('|V.2.1|Nhóm các họ<br>và quản lý dữ|c phần về Tích hợp dịch vụ<br>liệu lớn||||||','Nhóm các học phần về Tích hợp dịch vụ và quản lý dữ liệu lớn'),('|V.2.2|Nhóm các h<br>và phân tích|ọc phần về Khoa học dữ liệu<br>kinh doanh||||||','Nhóm các học phần về Khoa học dữ liệu và phân tích kinh doanh'),('|V.2.2|Định hướn<br>hệ thống t|g chuyên sâu về Các<br>ính toán thông minh||||||','Định hướng chuyên sâu về Các hệ thống tính toán thông minh'),('|V.2.1|Nhóm các h|ọc phần về Phát triển phần mềm v|à ứng dụn|g||||','Nhóm các học phần về Phát triển phần mềm và ứng dụng')]:
            with self.subTest(raw=raw):self.assertEqual(section_label(cells(raw)),expected)
    def test_first_group_exact(self):
        prev=cells('||**Khối kiến thứ**|**c chung**||||||');raw=cells('|**I**|**(****_chưa tính cá_**<br>**_Giáo dục thể_**<br>**_– An ninh_) **|**_c học phần Kỹ năng bổ trợ,_**<br>**_chất, Giáo dục Quốc phòng_**|**26**|||||')
        self.assertEqual(section_label(raw,prev),'Khối kiến thức chung (chưa tính các học phần Kỹ năng bổ trợ, Giáo dục thể chất, Giáo dục Quốc phòng – An ninh)');self.assertNotEqual(section_label(raw,[]),section_label(raw,prev))
    def test_direction_and_specialization(self):
        t='\n'.join([H,'|V|Khối kiến thức ngành||51|||||','|V.2|Kiến thức định hướng chuyên sâu||17|||||','|V.2A|Chuyên ngành Công nghệ quang tử|||||||','|1|INT1008|Lập trình|3|45||||','|V.2B|Định hướng chuyên sâu về Vật lý tính toán|||||||','|2|INT2210|Cấu trúc dữ liệu|4|45||||','|V.3|Các học phần bổ trợ||5|||||','|3|INT2204|Lập trình hướng đối tượng|3|45||||'])
        groups=grouped_rows(t,False);self.assertEqual(len(groups),3);self.assertIn('Chuyên ngành Công nghệ quang tử',groups[0][0]);self.assertNotIn('quang tử',groups[1][0]);self.assertIn('Vật lý tính toán',groups[1][0]);self.assertNotIn('Vật lý',groups[2][0]);self.assertEqual(section_depth('V.2A'),3)
        self.assertEqual([(v['code'],v['credits']) for _,v in groups],[(v['code'],v['credits']) for v in read_rows(t,False)])
    def test_unknown_not_inferred(self):
        t='\n'.join([H,'|V.2||||||||','|1|INT1008|Lập trình|3|45||||']);self.assertIn('nhãn chưa rõ',grouped_rows(t,False)[0][0])
    def test_date_delimiter_and_direction(self):
        t='26/09/2022\uf0b825/09/2022; M \uf03d x; 31/02/2023 – 02/03/2023';self.assertEqual(date_separator(t),'26/09/2022 – 25/09/2022; M \uf03d x; 31/02/2023 – 02/03/2023');self.assertEqual({v['kind'] for v in triage(t)},{'legacy_date_separator','reversed_date_range','invalid_calendar_date'})
