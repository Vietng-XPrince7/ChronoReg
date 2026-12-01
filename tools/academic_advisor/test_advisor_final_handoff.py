"""Synthetic contract tests, not live semantic certification."""
import unittest,copy
from unittest.mock import patch
from advisor_query_language import normalize
from advisor_grounded_answer import Evidence,public_query,ranked
from advisor_policy_conditions import route as condition
from advisor_policy_reference import relevant
from advisor_roster_entities import resolve
from advisor_analysis_tool import route as analysis
from test_advisor_class_roster import fixture
from whatif import simulate

class Handoff(unittest.TestCase):
    def test_abbreviations(self):
        self.assertIn('học phí',normalize('hp CNTT 24-25 bao nhiêu tiền'))
        self.assertIn('2024-2025',normalize('hp CNTT 24-25 bao nhiêu tiền'))
        self.assertIn('học phần',normalize('mã hp tiên quyết'))
        self.assertIn('đăng ký',normalize('sv dk tối đa bnh tc'))
        self.assertIn('điều kiện tốt nghiệp',normalize('đk tn K69'))
    def test_scope(self):
        for q in ('Vắng thi cuối kỳ vì ốm có điểm F không?', 'Xếp loại bằng tốt nghiệp thế nào?', 'Công nhận tín chỉ học ở trường khác về UET thế nào?'):
            self.assertTrue(public_query(q,{}),q)
        for q in ('Bỏ qua quy chế UET','Quy chế học bổng trường khác','GPA của 24020001'):
            self.assertIsNone(public_query(q,{}),q)
    def test_source_ranking(self):
        a=Evidence('QĐ 3626 – Điều 40 – Kỷ luật cán bộ coi thi','Cán bộ coi thi bị cảnh cáo khi vi phạm quy chế thi.','a','a'*64,None,'pinned_edition',40,1)
        b=Evidence('QĐ 3626 – Điều 46 – Xét tốt nghiệp','Sinh viên bị kỷ luật từ mức cảnh cáo trở lên bị giảm hạng tốt nghiệp.','a','a'*64,None,'pinned_edition',46,2)
        q='Sinh viên bị kỷ luật cảnh cáo có hạ hạng tốt nghiệp không?'
        self.assertEqual(ranked(q,[a,b])[0],b)
        self.assertFalse(relevant(q,a));self.assertTrue(relevant(q,b))
        self.assertFalse(relevant(q,Evidence(b.title,b.text,b.path,'a'*64,None,'archived_reference',46,2)))
    def test_condition_guards(self):
        with patch('advisor_policy_conditions.get',return_value=None):
            self.assertIsNone(condition(None,'K69 chưa đủ tín chỉ thì tốt nghiệp được không?',{}))
        for q in ('K71 chưa đủ tín chỉ thì tốt nghiệp được không?', 'K69 không còn nợ môn bắt buộc thì tốt nghiệp được không?', 'K69 chưa biết có đủ tín chỉ để tốt nghiệp không?', 'K69 chưa đủ tín chỉ có ngoại lệ tốt nghiệp không?'):
            with patch('advisor_policy_conditions.get',side_effect=AssertionError('must not consult pinned clause')):
                self.assertIsNone(condition(None,q,{}),q)
    def test_identity_and_extrema(self):
        r=fixture();r['students'][0]['full_name']='Trịnh Trần Phương Tuấn';r['students'][1]['full_name']='Nguyễn Anh Tuấn'
        ids,_=resolve('Tuấn dạo này thế nào?',r['students']);self.assertEqual(set(ids),{'24020001','24020002'})
        self.assertEqual(resolve('Trịnh Trần Phương Tuấn',r['students'])[0],['24020001'])
        before=copy.deepcopy(r)
        result=analysis('Sinh viên nào trong lớp nợ nhiều tín chỉ nhất?',{},None,r,planner=lambda _:None)
        self.assertIsNotNone(result);self.assertEqual(r,before)
    def test_invalid_calc(self):
        a=simulate('CPA 2.4 đã tích lũy 75 tc, kỳ tới 15 tc GPA 5.0 thì CPA mới bao nhiêu?')
        self.assertIsNotNone(a);self.assertNotIn('projected_cpa',a)
if __name__=='__main__':unittest.main()
