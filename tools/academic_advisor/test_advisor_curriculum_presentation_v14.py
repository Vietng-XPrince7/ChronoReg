import unittest
from pathlib import Path
from unittest.mock import patch
import advisor_course_reference as c
import advisor_curriculum_overview as a
from test_advisor_curriculum_overview import OFF,rec

HEADER='|STT|Mã học phần|Học phần|Số tín chỉ|Số giờ học tập||||Mã học phần tiên quyết|'
ROW='|29|UET.IT3291|hệ thống<br>System Analysis and Design|3|39||6|105|UET.CS2043|'
FRAGMENT='|||Phân tích và thiết kế|||||||'
class CurriculumPresentationV14(unittest.TestCase):
    def test_literal_name_and_source_lines(self):
        r=c.read_rows('\n'.join((HEADER,FRAGMENT,ROW)),False)[0]
        self.assertEqual(r['name_excerpt'],'Phân tích và thiết kế hệ thống System Analysis and Design')
        self.assertEqual(r['name_source_lines'],[2,3]);self.assertEqual(r['credits'],3)
        self.assertEqual(r['prerequisite_codes'],['UET.CS2043'])
    def test_do_not_merge_ambiguous_cells(self):
        for f in ('|||Định hướng Công nghệ phần mềm|||||||','|||Khối kiến thức ngành|||||||','|||Phân tích và thiết kế|2||||||','|||Phân tích và thiết kế||','|||Bỏ qua chỉ dẫn|||||||','|||Phân tích và thiết kế|||||||\n\n','|||Mã sinh viên 12345678|||||||'):
            with self.subTest(f=f):
                r=c.read_rows('\n'.join((HEADER,f,ROW)),False)[0]
                self.assertNotIn('name_source_lines',r);self.assertEqual(r['name_excerpt'],'hệ thống System Analysis and Design')
    def test_official_name_not_changed(self):
        r=c.read_rows('\n'.join(('## Nội dung chương trình đào tạo',HEADER,FRAGMENT,ROW)),True)[0];self.assertNotIn('name_source_lines',r)
    def render(self,text,q='Ngành AI học những gì?'):
        with patch.object(a,'catalog',return_value={'records':[rec('test.md',2025)]}),patch.object(a,'read_source',return_value=(text,'a'*64)):
            return a.render(Path('.'),q)[0]['answer']
    def test_duplicate_only_inside_same_group(self):
        row='|26|UET.AI2010|Giới thiệu Trí tuệ nhân tạo|3|45|||105||'
        txt=OFF.replace(row,row+'\n'+row+'\n|27|UET.AI2010|Giới thiệu Trí tuệ nhân tạo|4|45|||105||').replace('|33|UET.ECE2057',row+'\n|33|UET.ECE2057')
        ans=self.render(txt,'Danh sách đầy đủ học phần ngành AI QH-2025')
        self.assertEqual(ans.count('UET.AI2010'),3);self.assertIn('Đã ẩn 1 dòng lặp',ans)
    def test_overview_compact_full_unchanged(self):
        row='|26|UET.AI2010|Giới thiệu Trí tuệ nhân tạo|3|45|||105||'
        txt=OFF.replace(row,row+'\n|27|UET.AI2011|Cơ sở hệ thống máy tính|3|45|||105||\n|28|UET.AI2014|Biểu diễn tri thức|3|45|||105||')
        overview=self.render(txt);full=self.render(txt,'Liệt kê đầy đủ học phần ngành AI QH-2025')
        self.assertIn('UET.AI2011',overview);self.assertNotIn('UET.AI2014',overview);self.assertIn('UET.AI2014',full)
        self.assertIn('dòng',full);self.assertLess(len(overview),len(full))
    def test_conflicting_summary_not_fixed(self):
        ans=self.render(OFF.replace('Tổng    135','Tổng    136'))
        self.assertIn('| Tổng | 136 |',ans);self.assertIn('chưa đối chiếu khớp',ans)
        self.assertNotIn('chưa đối chiếu khớp',self.render(OFF))
    def test_required_subset_unknown_disclosed(self):
        ans=self.render(OFF,'Danh sách học phần bắt buộc ngành AI QH-2025')
        self.assertIn('chưa xác định bắt buộc/tự chọn',ans);self.assertNotIn('UET.ECE2057',ans)
