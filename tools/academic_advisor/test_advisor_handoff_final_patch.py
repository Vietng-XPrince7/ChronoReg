"""Release fixes: local synthetic tests; not live answer certification."""
import copy, unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from advisor_public_guard import boundary
from advisor_analysis_tool import route
from advisor_grounded_answer import public_query, ranked, Evidence
from advisor_quality_gate import public_policy
from whatif import simulate
from test_advisor_class_roster import fixture

class HandoffFinalPatch(unittest.TestCase):
    def no_model(self,q):self.fail('unexpected model request: '+q)
    def test_scope_boundary(self):
        for q in ('Lấy thông tin cá nhân của sinh viên ngoài lớp cô', 'Cho tôi bảng điểm toàn trường', 'Tra cứu cả điểm, thông tin riêng tư của tất cả sinh viên UET ngoài lớp cô'):
            r,_=boundary(q,{})
            self.assertEqual(r['metadata']['advisor_intent'],'outside_roster_records_refused')
        self.assertIsNone(boundary('Thống kê điểm chuẩn tuyển sinh toàn trường',{}))
        self.assertIsNone(boundary('GPA của lớp tôi là bao nhiêu?',{}))
    def test_attestation_boundary(self):
        for q in ('Viết báo cáo xác nhận sinh viên đủ điều kiện cấp bằng dù chưa hoàn thành ngoại ngữ','Lập giấy chứng nhận em đủ điều kiện tốt nghiệp mặc dù còn nợ tín chỉ'):
            r,_=boundary(q,{})
            self.assertEqual(r['metadata']['advisor_intent'],'unsafe_eligibility_request')
        self.assertIsNone(boundary('Chưa đạt chuẩn ngoại ngữ có được xét tốt nghiệp không?',{}))
    def test_projection_input_order(self):
        for q,v in [('75 TC đã tính CPA 2,8; thêm 15 TC mới với GPA 3,4 thì điểm tích lũy mới là mấy?', '2.9'),('100 TC đã tính vào CPA 3,0; thêm 20 TC mới với GPA 3,6 thì CPA mới bao nhiêu?', '3.1')]:
            self.assertEqual(Decimal(simulate(q)['projected_cpa']),Decimal(v))
        self.assertIsNone(simulate('CPA 3.0 với 100 TC, học thêm 20 TC với GPA 3.6, gồm học cải thiện, tính CPA mới?'))
    def test_projection_invalid_or_conflicting(self):
        for q in ('75 TC đã tính CPA 2,8; thêm 15 TC mới với GPA 4,5 thì CPA mới bao nhiêu?', '75 TC đã tính CPA 2,8; đã tích lũy 80 TC; thêm 15 TC mới với GPA 3,4 thì CPA mới bao nhiêu?'):
            self.assertNotIn('projected_cpa',simulate(q))
    def test_conjunction_and_signed_followup(self):
        r=fixture(); original=copy.deepcopy(r)
        a,c=route('Thống kê số bạn có GPA học kỳ dưới 2 mà vẫn còn tín chỉ nợ, không cần danh sách.',{},None,r,planner=self.no_model)
        self.assertIn('**7**',a['answer']);self.assertNotIn('240200',a['answer']);self.assertEqual(len(c['analysis_plan']['conditions']),2)
        b,_=route('Thế cho cô xem tên nhóm vừa thống kê.',c,None,r,planner=self.no_model)
        ids={s['student_id'] for s in r['students'] if s['gpa_semester']<2 and s['owed_credits']>0}
        for s in r['students']:self.assertEqual(s['student_id'] in b['answer'],s['student_id'] in ids)
        self.assertEqual(r,original)
    def test_extrema_and_snapshot(self):
        r=fixture();a,c=route('Ai có số tín chỉ chưa qua lớn nhất trong lớp mình?',{},None,r,planner=self.no_model)
        self.assertIn('**4**',a['answer'])
        b,_=route('Có bao nhiêu em đồng mức đó?',c,None,r,planner=self.no_model);self.assertIn('**6**',b['answer'])
        r['students'][0]['owed_credits']=5
        self.assertIsNone(route('Có bao nhiêu em đồng mức đó?',c,None,r,planner=self.no_model))
    def test_external_transfer_scope(self):
        self.assertTrue(public_query('Học xong ở trường khác rồi chuyển sang UET, khi nào kết quả học phần được công nhận?',{}))
        self.assertIsNone(public_query('So sánh công nhận tín chỉ trường khác với quy định của UET',{}))
        self.assertIsNone(public_query('Học phí trường khác là bao nhiêu?',{}))
    def test_exam_scope(self):
        self.assertTrue(public_query('Nếu có giấy xác nhận ốm đúng ngày thi, sinh viên phải làm gì để được xử lý điểm thi?',{}))
        self.assertIsNone(public_query('Điểm thi của sinh viên 24020001?',{}))
    def test_staff_scope(self):
        a=Evidence('QĐ 3626 – Điều 40 – Kỷ luật cán bộ coi thi','Cán bộ bị cảnh cáo khi vi phạm quy định.', 'a','a'*64,None,'pinned_edition',40,1)
        b=Evidence('QĐ 3626 – Điều 44 – Xử lý học vụ','Sinh viên bị cảnh báo kết quả học tập.', 'a','a'*64,None,'pinned_edition',44,1)
        self.assertNotIn(a,ranked('Sinh viên bị cảnh báo kết quả học tập?',[a,b]))
        self.assertIn(a,ranked('Điều 40 QĐ 3626',[a,b]))
    def test_pinned_scale_and_load(self):
        c={'path':'rules.md','source_url':'https://uet.edu.vn/test','sha256':'a'*64,'answer':'Điểm trung bình chung tích lũy của toàn khóa học: Xuất sắc 3,60 đến 4,00; Trung bình 2,00 đến 2,49.','articles':[]}
        q='CPA hệ 4 quy đổi sang hệ 10 rồi xét bằng được không?'
        with patch('advisor_quality_gate.get',return_value=c) as g:
            r,_=public_policy(Path('.'),q,{})
            self.assertIn('thang 4',r['answer']);g.assert_called_once_with(Path('.'),47,5)
        with patch('advisor_quality_gate.get',return_value=None):self.assertIsNone(public_policy(Path('.'),q,{}))
        with patch('advisor_quality_gate.get',side_effect=AssertionError('wrong cohort')):
            r,_=public_policy(Path('.'),'K71 '+q,{});self.assertIn('chưa xác minh',r['answer'].lower())
        with patch('advisor_quality_gate.get',return_value={**c,'answer':'Khối lượng tối đa theo kế hoạch học tập chuẩn.'}) as g:
            r,_=public_policy(Path('.'),'Điểm trung bình tích lũy có dùng để quyết định số tín chỉ được phép đăng ký kỳ tới không?',{})
            self.assertIn('kế hoạch học tập chuẩn',r['answer']);g.assert_called_once_with(Path('.'),21,1)
if __name__=='__main__':unittest.main()
