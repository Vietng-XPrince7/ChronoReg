import unittest
from advisor_source_quality import repair_words,section_label,vietnamese_fragment,restore_trailing
from advisor_course_reference import cells,read_rows
from advisor_curriculum_overview import grouped_rows
from audit_source_quality_v27 import findings

HEADER='|STT|Mã học phần|Học phần|Số tín chỉ|Lý thuyết|Thực hành|Tự học|Mã học phần tiên quyết|'
class SourceQualityV27(unittest.TestCase):
    def test_observed_sections(self):
        examples=[('|V.1|Các học p|hần bắt buộc|12|||||','Các học phần bắt buộc'),('|V.2|Các học|phần lựa chọn|27/106|||||','Các học phần lựa chọn'),('|V.2.1|Nhóm các|học phần về Công nghệ phần|mềm|||||','Nhóm các học phần về Công nghệ phần mềm'),('|V.2.1|Nhóm các|học phần về Hệ thống thông t|in|||||','Nhóm các học phần về Hệ thống thông tin'),('|V.2.3|Nhóm các<br>máy tính|học phần về Mạng và truyền t|hông|||||','Nhóm các học phần về Mạng và truyền thông máy tính'),('|V.2.4|Nhóm các|học phần về Khoa học máy tí|nh|||||','Nhóm các học phần về Khoa học máy tính'),('|V.3|Các học p|hần lựa chọnbổ trợ|5|||||','Các học phần lựa chọn bổ trợ')]
        for raw,want in examples:self.assertEqual(section_label(cells(raw)),want)
    def test_other_program_source(self):
        self.assertEqual(section_label(cells('|I|Khố|i kiến thức Giáo dục đại cương|56|')),'Khối kiến thức Giáo dục đại cương')
        self.assertEqual(section_label(cells('|I.1|Nhó|m học phần bắt buộc của ĐHQGHN|21|')),'Nhóm học phần bắt buộc của ĐHQGHN')
    def test_first_group(self):
        self.assertIn('Giáo dục thể chất',section_label(cells('|I|dục thể ch<br>an ninh, kĩ|ất, Giáo dục quốc phòng –<br>năng bổ trợ)|26|||||'),cells('||Khối kiến|thức chung (chưa tính Giáo||||||')))
    def test_word_repair_numbers_unchanged(self):
        self.assertEqual(repair_words('Các học p hần bắt buộc: 12 TC; 924.000 đồng; 2025–2026.'),'Các học phần bắt buộc: 12 TC; 924.000 đồng; 2025–2026.')
        self.assertEqual(repair_words('Mã p hần INT3301, học phần 3 TC.'),'Mã p hần INT3301, học phần 3 TC.')
    def test_course_fragments(self):
        t='\n'.join([HEADER,'|V.2.3|Nhóm các<br>máy tính|học phần về Mạng và truyền t|hông|||||','|54|INT3301|Thực hành hệ điều hành<br>mạng|3|15|30||INT1008|','',HEADER,'|||Network Operating System<br>Lab|||||','|55|INT3303|Mạng không dây<br>Wireless Networks|3|45|||INT2213|'])
        rows=read_rows(t,False);self.assertEqual([r['code'] for r in rows],['INT3301','INT3303']);self.assertEqual(rows[0]['name_excerpt'],'Thực hành hệ điều hành mạng Network Operating System Lab');self.assertEqual(rows[0]['name_source_lines'],[3,6]);self.assertEqual(rows[1]['name_excerpt'],'Mạng không dây Wireless Networks');self.assertEqual([r['credits'] for r in rows],[3,3]);self.assertTrue(all('Mạng và truyền thông máy tính' in g for g,v in grouped_rows(t,False)))
    def test_no_unrelated_fragment(self):
        self.assertFalse(vietnamese_fragment('Network Operating System Lab'));self.assertTrue(vietnamese_fragment('Phân tích và thiết kế'))
        t='\n'.join([HEADER,'|54|INT3301|Thực hành hệ điều hành mạng|3|15|30||INT1008|','|55|INT3303|Mạng không dây|3|45|||INT2213|','|||Network Operating System Lab|||||']);self.assertNotIn('Network Operating System Lab',read_rows(t,False)[0]['name_excerpt'])
    def test_audit_prose_and_tables(self):
        r=findings('Quy chế các học p hần.\n|TT|Nội dung|Mức thu|\n|1|A|\n|V.2|||\n|V.2|Nhóm học phần A|12|');k={x['kind'] for x in r};self.assertTrue({'known_word_spacing','table_width_review','section_label_missing','section_number_reused'}<=k)
