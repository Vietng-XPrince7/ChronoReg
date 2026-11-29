"""Source coverage on real archived bytes; holds are intentional, not failed answers."""
import os,unittest
from pathlib import Path
from unittest.mock import patch
from advisor_uet_fast import route_public,admissions
from quality import norm
from tuition import postgraduate_rate,PG_SOURCES
from scholarship import scoped_rate
import test_advisor_unified_public as unified_tests
ROOT=Path(os.environ.get('CHRONOREG_TEST_REPO',Path(__file__).resolve().parents[2]))

class UnifiedCoverage(unittest.TestCase):
    def assert_answer(self,q,*parts):
        r=route_public(ROOT,q,{})
        self.assertIsNotNone(r,q);a=norm(r[0]['answer']);self.assertTrue(all(norm(p) in a for p in parts),(q,r[0]['answer']))
        return r[0]
    def test_postgraduate_period_and_unit(self):
        for q,expected in [('Cao học khóa 2024 năm học 2024–2025 học lại môn 5 tín chỉ hết bao nhiêu?','5.380.000'),('NCS khóa 2023 học phí học lại 2 tín chỉ năm học 2024–2025 bao nhiêu?','2.436.000'),('Thạc sĩ khóa 2023 học phí một năm năm học 2024–2025 bao nhiêu?','33.000.000'),('Tiến sĩ khóa 2024 học phí mỗi tháng năm học 2026–2027 bao nhiêu?','4.500.000'),('Cao học khóa 2024 năm học 2025–2026 học lại môn 4 tín chỉ hết bao nhiêu?','4.576.000')]:
            with self.subTest(q=q):self.assert_answer(q,expected)
    def test_postgraduate_extension(self):
        self.assert_answer('Theo quyết định năm 2022, NCS kéo dài thời gian đào tạo đóng học phí bao nhiêu?','50%','niên chế')
        self.assert_answer('Theo quyết định năm 2022, thạc sĩ kéo dài học phí có giống tiến sĩ không?','Không','tín chỉ thực tế','50%')
    def test_postgraduate_hold(self):
        r=self.assert_answer('Học viên cao học tuyển năm 2022 học phí một năm năm học 2022–2023 bao nhiêu?','giữ lại','chưa thể xác nhận');self.assertEqual(r['metadata']['advisor_intent'],'uet_postgraduate_fee_source_hold');self.assertFalse(r['metadata']['advisor_sources'])
        self.assertNotIn('30.000.000',r['answer'])
    def test_postgraduate_invalid(self):
        for q in ('Học phí thạc sĩ khóa 2024 năm học 2022–2023 theo năm?', 'Thạc sĩ trường HUTECH khóa 2024 năm học 2024–2025 học phí một năm?', 'Học phí thạc sĩ khóa 2024 năm học 2024–2025 và 2025–2026 mỗi năm?', 'NCS khóa 2024 năm học 2024–2025 học phí mỗi tín chỉ lần đầu?'):
            self.assertIsNone(postgraduate_rate(ROOT,q),q)
    def test_rate_generalization(self):
        for q,expected in [('Năm học 2023–2024, CTĐT chuẩn K68 học bổng xuất sắc bao nhiêu một tháng?','2.990.000'),('K70 CTĐT chuẩn học bổng loại khá năm học 2025–2026 mấy tiền/tháng?','3.400.000'),('So sánh mức học bổng giỏi chương trình chuẩn và ĐMKTKT khóa 2025 năm học 2025–2026','600.000')]:
            with self.subTest(q=q):self.assert_answer(q,expected)
    def test_rate_scope_boundary(self):
        for q in ('Học bổng khá CTĐT chuẩn K70 năm học 2023–2024 bao nhiêu?', 'Học bổng giỏi chương trình chuẩn và ĐMKTKT K69 năm học 2025–2026 bao nhiêu?', 'Học bổng khá K69 chương trình chuẩn năm học 2025–2026 HUTECH mấy tiền?'):
            self.assertIsNone(scoped_rate(ROOT,q),q)
    def test_scholarship_rules(self):
        self.assert_answer('Quỹ học bổng KKHT năm 2026 tối thiểu bao nhiêu phần trăm học phí?','8%','Điều 6')
        self.assert_answer('Theo QĐ 1931 năm 2026, có trợ cấp xã hội vẫn được xét học bổng KKHT không?','vẫn được xét','Điều 7 khoản 5')
    def test_notices(self):
        for q,parts in [('UET năm 2025 thời gian phản hồi sai sót dữ liệu HSA?',['29/7/2025','02/8/2025']),('UET năm 2026 kiểm tra HSA đến hết ngày nào?',['20/7/2026']),('Hạn đăng ký nguyện vọng xét tuyển UET năm 2026 trên hệ thống Bộ?',['17h00','14/7/2026']),('Năm 2026 có nhiều giải cùng môn thi UET cộng điểm thế nào?',['cao nhất','3 điểm']),('UET năm 2025 cảnh báo giấy báo giả yêu cầu chuyển tiền du học ngắn hạn?',['không chuyển tiền'])]:
            with self.subTest(q=q):self.assert_answer(q,*parts)
    def test_notices_holds_and_period(self):
        r=self.assert_answer('Năm 2026 UET có bao nhiêu ngành trong danh mục học bổng Nghị định 179?','danh mục tham khảo','chưa thể xác nhận');self.assertFalse(r['metadata']['advisor_sources']);self.assertNotIn('18/20',r['answer'])
        q='UET năm 2024 thời gian phản hồi sai sót dữ liệu HSA?';self.assertIsNone(admissions(ROOT,q,norm(q)))
        with patch('advisor_evidence.fresh_ledger',return_value=[{'source_path':'data/raw/uet/markdown/2026/thong_bao_kiem_tra_du_lieu_HSA_2026.md'}]):
            self.assertIsNone(route_public(ROOT,'UET năm 2026 kiểm tra HSA đến hết ngày nào?',{}))
    def test_foundation_and_jobs(self):
        self.assert_answer('UET thành lập ngày nào, theo quyết định gì?','25/05/2004','92/2004')
        self.assert_answer('Ngành Kỹ thuật Robot K70 có những vị trí việc làm nào sau khi tốt nghiệp?','kỹ sư','tư vấn','nghiên cứu viên')
    def test_cross_topic_outcomes_and_isolation(self):
        h,c=unified_tests.UnifiedPublic().client();token=None
        for q,parts in [('Em là sinh viên ngành Kỹ thuật Robot khóa K70.',['QH-2025']),('Vậy ngoại ngữ đầu ra của em yêu cầu mức nào?',['3/6','Robot']),('Năm học 2025–2026 học bổng giỏi của CTĐT chuẩn K70 là bao nhiêu?',['3.500.000']),('Quay lại ngành ban đầu nhé, sau khi ra trường em có thể làm nghiên cứu viên không?',['Robot','nghiên cứu viên'])]:
            d=h.ask(c,q,token);self.assertTrue(all(norm(x) in norm(d['answer']) for x in parts),d['answer']);token=d.get('context_token');self.assertTrue(token)
        d=h.ask(c,'Chuẩn ngoại ngữ ngành em là bao nhiêu?');self.assertIn('ngành nào',d['answer']);self.assertNotIn('Robot',d['answer']);self.assertFalse(d.get('context_token'))
        d=h.ask(c,'Chuẩn ngoại ngữ ngành em là bao nhiêu?',token,engine='lora');self.assertEqual(d['answer'],'original');self.assertFalse(d.get('context_token'))

class UnifiedDeliveryQuality(unittest.TestCase):
    def test_concise_comparison_and_blocks(self):
        from test_advisor_unified_public import UnifiedPublic
        h,c=UnifiedPublic().client()
        a=h.ask(c,'Chương trình đào tạo CNTT K69 và K70 khác nhau ở những điểm nào?')
        self.assertIn('136',a['answer']);self.assertIn('135',a['answer']);self.assertIn('giảm 1 tín chỉ',a['answer']);self.assertLess(len(a['answer'].split()),350)
        a=h.ask(c,'KHMT khóa 2025 có các khối kiến thức nào và mỗi khối bao nhiêu tín chỉ?')
        self.assertIn('135',a['answer']);self.assertIn('63',a['answer']);self.assertNotIn('Một số học phần tiêu biểu',a['answer']);self.assertLess(len(a['answer'].split()),150)
    def test_career_relevance_and_thesis(self):
        from test_advisor_unified_public import UnifiedPublic
        h,c=UnifiedPublic().client();a=h.ask(c,'Mình muốn trở thành Data Engineer, đang học CNTT K69. Dựa trên chương trình đào tạo, nên ưu tiên những học phần nào và tại sao?')['answer']
        self.assertIn('INT3229',a);self.assertIn('INT2211',a);self.assertIn('truy vấn dữ liệu',a);self.assertNotIn('INT3108',a)
        a=h.ask(c,'Mình đang phân vân giữa làm khóa luận và học các môn thay thế. Hãy so sánh hai phương án đối với sinh viên HTTT K70.')['answer'];self.assertIn('Về lựa chọn',a);self.assertIn('10 tín chỉ',a);self.assertIn('6 tín chỉ',a)
    def test_continuation_not_guessing(self):
        from advisor_structured_corpus import sections
        prefix='| STT | Mã học phần | Học phần | Số tín chỉ |\n|---|---|---|---|\n| 1 | INT1008 | Nhập môn lập trình | 3 |\n'
        gap='| | | | |\n|---|---|---|---|\n'
        row='| 2 | INT2215 | Lập trình nâng cao | 4 |\n'
        def rows(t):return [v for _,v,k in sections(t) if k=='table_row']
        self.assertEqual(len(rows(prefix+gap+row)),2)
        for bad in (row.replace('| 2 |','| 4 |'),row.replace('INT2215','???'),row.replace('| 4 |','| ? |'), '| 2 | INT2215 | 4 |\n'):
            self.assertEqual(len(rows(prefix+gap+bad)),1)
        self.assertEqual(len(rows(prefix+'## Bảng khác\n'+gap+row)),1)

    def test_short_browser_paraphrases(self):
        h,c=unified_tests.UnifiedPublic().client()
        for q in ('So sánh chương trình CNTT K69 và K70.', 'So sánh chương trình KHMT K69 và K70.'):
            d=h.ask(c,q);self.assertIn('136',d['answer']);self.assertIn('135',d['answer']);self.assertEqual(d['metadata']['advisor_intent'],'curriculum_structure_comparison')
        d=h.ask(c,'Mình học HTTT K70, nên làm khóa luận hay học môn thay thế?');self.assertIn('Về lựa chọn',d['answer']);self.assertIn('10 tín chỉ',d['answer']);self.assertIn('6 tín chỉ',d['answer'])
        self.assertTrue(d.get('context_token'))
        d=h.ask(c,'Ngành mình yêu cầu bao nhiêu tín chỉ?');self.assertIn('ngành nào',d['answer']);self.assertNotIn('135',d['answer'])
