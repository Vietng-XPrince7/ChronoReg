import unittest
from unittest.mock import patch
from pathlib import Path
import advisor_curriculum_overview as a

# Representative layout of the actual 2025 official HTML and team OCR sources.
OFF='''## Nội dung chương trình đào tạo
**1. Tóm tắt chương trình đào tạo**
STT    Nội dung    Số TC
I    Khối kiến thức Giáo dục đại cương    56
II    Khối kiến thức Giáo dục chuyên nghiệp    63
III    Khối kiến thức bổ trợ    3
IV    Khối kiến thức thực tập và tốt nghiệp    13
Tổng    135
**2. Khung chương trình đào tạo**
| | | | | | | | | |
|---|---|---|---|---|---|---|---|---|
|STT|Mã học phần|Học phần|Số tín chỉ|Số giờ học tập||||Mã học phần tiên quyết|
|Lý thuyết|Thực hành|Bài tập|Tự học|
|I||Khối kiến thức Giáo dục đại cương|56||||||
|I.1||Nhóm học phần bắt buộc của ĐHQGHN|21||||||
|1|PHI1006|Triết học Mác Lênin|3|42|6||102||
|II||Khối kiến thức Giáo dục chuyên nghiệp|63||||||
|II.1||Nhóm học phần cơ sở ngành|24||||||
|II.1.1||Bắt buộc|21||||||
|26|UET.AI2010|Giới thiệu Trí tuệ nhân tạo|3|45|||105||
|II.1.2||Tự chọn|3||||||
|33|UET.ECE2057|Tín hiệu và hệ thống|3|45|||105||
## Hướng dẫn thực hiện
|STT|Mã học phần|Học phần|PLO1|
|1|UET.AI2010|Không phải tín chỉ|4|
'''
TEAM='''# **1. Tóm tắt yêu cầu chương trình đào tạo**
**Tổng số tín chỉ của chương trình đào tạo (** **_Chưa tính các học phần Giáo dục thể chất_ ): 136 tín chỉ**
- **Khối kiến thức chung theo lĩnh vực 19 tín chỉ**
**2. Khung chương trình đào tạo**
|STT|Mã học phần|Học phần|Số tín chỉ|
|I||Khối kiến thức chung|26|
|1|PHI1006|Triết học Mác Lênin|3|
'''
def rec(path,year,program='artificial-intelligence',end=None):
 return dict(collection='official_uet_extractions',content_kind='curriculum',program_identifier=program,cohort_from=year,cohort_to=end,content_path=path,edition=path,content_sha256='a'*64,doc_id=path,source_url='https://uet.edu.vn/')
class CurriculumOverview(unittest.TestCase):
 def test_intent(self):
  for q in ('Nội dung chương trình đào tạo ngành AI là gì?','Ngành AI học những gì?','Ngành Khoa học máy tính học các môn gì?','CTĐT ngành Công nghệ kỹ thuật cơ điện tử gồm những gì?','Danh sách học phần ngành CNTT K69'):
   self.assertIsNotNone(a.query(q),q)
  for q in ('Em nên học gì để theo ngành AI UET?','Điều kiện tốt nghiệp ngành CNTT','Học phí chương trình đào tạo ngành CNTT','Ngành CNTT có bao nhiêu tín chỉ?','CTĐT ngành AI QH-2025 có học phần UET.AI2010 bao nhiêu tín chỉ?','Nội dung chương trình đào tạo ngành AI của em','Nội dung CTĐT ngành AI khóa 2030','So sánh CTĐT ngành AI 2025 và 2026'):
   self.assertIsNone(a.query(q),q)
 def test_summary_layouts(self):
  self.assertIn(('total','Tổng',135),a.summary(OFF));self.assertEqual(len(a.summary(OFF)),5)
  data=a.summary(TEAM);self.assertEqual([x[2] for x in data],[136,19]);self.assertIn('Chưa tính',data[0][1])
  self.assertEqual(a.summary('**1. Tóm tắt chương trình đào tạo**\n| I | Khối kiến thức | 7 |'),[])
 def test_grouping(self):
  r=a.grouped_rows(OFF,True);self.assertEqual([v['code'] for g,v in r],['PHI1006','UET.AI2010','UET.ECE2057']);self.assertIn('Bắt buộc',r[1][0]);self.assertNotIn('Bắt buộc',r[2][0]);self.assertIn('Tự chọn',r[2][0])
 def test_no_year_and_explicit(self):
  records=[rec('old.md',2022,end=2024),rec('new.md',2025)]
  with patch.object(a,'catalog',return_value={'records':records}),patch.object(a,'read_source',return_value=(OFF,'a'*64)) as read:
   r=a.route(Path('.'),'Ngành AI học những gì?',{})[0];self.assertIn('mới nhất trong kho lưu trữ',r['answer']);self.assertIn('135',r['answer']);self.assertIn('UET.AI2010',r['answer']);self.assertEqual(read.call_args.args[1],'new.md');self.assertEqual(r['metadata']['answer_completeness'],'not_verified')
   r=a.route(Path('.'),'Nội dung CTĐT ngành AI K69',{})[0];self.assertEqual(read.call_args.args[1],'old.md');self.assertIn('QH-2024',r['answer'])
 def test_versions_and_exclusion(self):
  records=[rec('new.md',2025),rec('second.md',2025)]
  with patch.object(a,'catalog',return_value={'records':records,'owner_excluded_documents':[{'source_path':'second.md'}]}),patch.object(a,'read_source',return_value=(OFF,'a'*64)):
   r=a.route(Path('.'),'Danh sách học phần tự chọn ngành AI QH-2025',{})[0];self.assertIn('UET.ECE2057',r['answer']);self.assertNotIn('UET.AI2010',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),1)
  with patch.object(a,'catalog',return_value={'records':records}),patch.object(a,'read_source',side_effect=ValueError('held')):
   self.assertIsNone(a.route(Path('.'),'Ngành AI học gì?',{}))
  self.assertIsNone(a.route(Path('.'),'Ngành AI học gì?',{'kind':'student'}))
 def test_hold_one_edition(self):
  with patch.object(a,'catalog',return_value={'records':[rec('a.md',2025),rec('b.md',2025)]}),patch.object(a,'read_source',side_effect=[ValueError('held'),(OFF,'a'*64)]):
   r=a.route(Path('.'),'Ngành AI học gì?',{})[0];self.assertIn('chưa đọc được nguồn',r['answer']);self.assertEqual(r['metadata']['source_path'],'b.md')

class CurriculumIntegrityV12(unittest.TestCase):
 def test_split_summary_merged_cells(self):
  s='''|**1. Tó**|**m tắt chương trình đào tạo**||||||
|STT|Nội dung                       Số TC||||||
|I|Khối kiến thức Giáo dục đại cương           56||||||
|I.1|Nhóm học phần bắt buộc                   21||||||
|II|Khối kiến thức Giáo dục chuyên nghiệp       63||||||
|III|Khối kiến thức bổ trợ                  3||||||
|IV|Khối kiến thức thực tập và tốt nghiệp     13||||||
||Tổng                                      135||||||
|**2. Kh**|**ung chương trình đào tạo**||||||
|I|Khối kiến thức khác                     99||||||'''
  self.assertEqual([x[2] for x in a.summary(s)],[56,63,3,13,135])
 def test_split_summary_separate_cells_and_padding(self):
  s='''|1. Tó|m tắt chương trình đào tạo|||
|STT|Nội dung|Số TC||
|I|Khối kiến thức Giáo dục đại cương|56||
||Tổng|150||
|2. K|hung chương trình đào tạo|||
|I|Khối kiến thức sai|99||'''
  self.assertEqual([x[2] for x in a.summary(s)],[56,150])
 def test_no_summary_header_no_guess(self):
  self.assertEqual(a.summary('|1. Tó|m tắt chương trình đào tạo|\n|I|Khối kiến thức  56|\n||Tổng  135|'),[])
 def test_condition_only_blank_codes(self):
  s=OFF.replace('|II||Khối', '|2||Giáo dục thể chất|4||||||\n|3||Giáo dục quốc phòng – an ninh|8||||||\n|II||Khối')
  rows=a.grouped_rows(s,True)
  self.assertEqual([(r['name_excerpt'],r['credits']) for _,r in rows if not r['code']],[('Giáo dục thể chất',4),('Giáo dục quốc phòng – an ninh',8)])
  self.assertEqual(len(a.grouped_rows(s.replace('|2||Giáo dục thể chất|4||||||','\n|2||Giáo dục thể chất|4||||||'),True)),3)
 def test_directions_kept(self):
  s=OFF.replace('|33|UET.ECE2057','|||Định hướng Hệ thống thông minh|||||||\n|33|UET.ECE2057')
  self.assertIn('Định hướng Hệ thống thông minh',a.grouped_rows(s,True)[-1][0])
 def test_newer_part_gap_disclosed_and_subject_first(self):
  records=[rec('old.md',2022,end=2024),dict(rec('intro.md',2025),content_kind='overview')]
  with patch.object(a,'catalog',return_value={'records':records}),patch.object(a,'read_source',return_value=(OFF,'a'*64)):
   answer=a.render(Path('.'),'Ngành AI học những gì?')[0]['answer']
   self.assertIn('chưa có bảng nội dung CTĐT',answer)
   self.assertLess(answer.index('UET.AI2010'),answer.index('PHI1006'))
 def test_old_explicit_unit_and_trailing_colon(self):
  s='''# **1. Tóm tắt yêu cầu chương trình đào tạo**
|Tổng số tín|chỉ của chương trình đào tạo:|151 tín chỉ||
|– Khối kiến|thức chung:|21 tín chỉ||
|+ Các học p|hần tự chọn|3/6 tín chỉ||
|2. Khung ch|ương trình đào tạo|||
|Tổng số tín chỉ|99 tín chỉ|||'''
  self.assertEqual([x[2] for x in a.summary(s)],[151,21])
  self.assertEqual(a.summary('# 1. Tóm tắt yêu cầu chương trình đào tạo\n**Tổng số tín chỉ của CTĐT** (chưa tính GDTC): **152** tín chỉ:')[0][2],152)

class CurriculumClippedSummary(unittest.TestCase):
 def test_confirmed_clipped_unit_and_nested_block(self):
  fixture="""# 1. Tóm tắt yêu cầu chương trình đào tạo
Tổng số tín chỉ của chương trình đào tạo: 136 tín chỉ
- Khối kiến thức chung: 26 tín chỉ
- Khối kiến thức chung theo lĩnh vực 19 tín ch
- Khối kiến thức chung cho khối ngành 10 tín chỉ
- Khối kiến thức chung cho nhóm ngành 30 tín chỉ
- Khối kiến thức ngành 51 tín chỉ
- _+ Khối kiến thức bổ trợ: 05 tín chỉ_
2. Chương trình đào tạo
|II|Khối kiến th|ức theo lĩnh vực|19|||||"""
  self.assertEqual([x[2] for x in a.summary(fixture)],[136,26,19,10,30,51])
  self.assertEqual([x[2] for x in a.summary(fixture.replace('|19|||||','|18|||||'))],[136,26,10,30,51])
  self.assertEqual([x[2] for x in a.summary(fixture.replace('|II|','|II.1|'))],[136,26,10,30,51])
