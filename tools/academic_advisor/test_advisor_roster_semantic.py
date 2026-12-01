import copy, unittest
import advisor_roster_semantic as S
from test_advisor_class_roster import fixture

class SemanticRosterTests(unittest.TestCase):
    def setUp(self): self.r=fixture()
    def ask(self,q,p=None,planner=None,early=True,explicit=None):return S.route(q,p or {},explicit,self.r,planner=planner,early=early)
    def test_four_turn_reproduction(self):
        st=self.r['students'][0];st.update(full_name='Sơn Tùng MTP',gpa_semester=3.78,cpa=3.78,drl=93,owed_credits=0,accumulated_credits=84)
        st['assessment'].update(scholarship_priority=True,scholarship_tier='Xuất sắc')
        r,p=self.ask('các em học sinh lớp tôi học hành như nào');self.assertIn('30 sinh viên',r['answer']);self.assertIn('780',r['answer']);self.assertIn('trung bình',r['answer']);self.assertNotIn('Lộ trình',r['answer'])
        r,p=self.ask('bao nhiêu em nữ',p);self.assertIn('chưa có trường giới tính',r['answer']);self.assertNotIn('GPA',r['answer'])
        r,p=self.ask('em sơn tùng mtp học hành như nào',p);self.assertEqual(p['mssv'],st['student_id']);self.assertIn('3,78',r['answer']);self.assertIn('Môn có điểm cao',r['answer'])
        r,p=self.ask('em này có được học bổng k',p);self.assertIn('đạt tiêu chí sàng lọc',r['answer']);self.assertIn('không phải quyết định chính thức',r['answer']);self.assertNotIn('Lộ trình',r['answer'])
    def test_every_student_natural(self):
        for st in self.r['students']:
            for q in (f'{st["full_name"]} học hành thế nào?',f'Em {st["student_id"]} học ra sao?'):
                r,p=self.ask(q);self.assertEqual(p['mssv'],st['student_id']);self.assertIn(S.C.fmt(st['gpa_semester']),r['answer']);self.assertIn(st['student_id'],r['answer'])
                rr,pp=self.ask('em này có được học bổng k',p);self.assertEqual(pp['mssv'],st['student_id']);self.assertIn('không phải quyết định chính thức',rr['answer'])
    def test_trend(self):
        r,p=self.ask('Các em lớp tôi tiến bộ qua các kỳ không?');self.assertIn('2025.1',r['answer']);self.assertIn('trung bình điểm hệ 10',r['answer']);self.assertIn('không phải GPA',r['answer'])
    def test_missing_gender_and_recorded_values(self):
        r,p=self.ask('bao nhiêu em nữ');self.assertIn('chưa có trường giới tính',r['answer'])
        self.r['students'][0]['gioi_tinh']='Nữ';self.r['students'][1]['gioi_tinh']='Nam';r,p=self.ask('bao nhiêu em nữ');self.assertIn('1 sinh viên nữ',r['answer']);self.assertIn('28 hồ sơ chưa xác định',r['answer'])
    def test_planner_and_invalid_output(self):
        q='Bức tranh thành tích chung của lớp tôi thế nào?'
        r,p=self.ask(q,planner=lambda x:S.simple('overview'),early=False);self.assertEqual(r['metadata']['roster_plan_source'],'local_slm_typed');self.assertIn('780',r['answer'])
        for bad in ({},S.simple('unsupported'),{'operation':'shell','metric':'none','operator':'none','threshold':0},S.simple('scholarship')):self.assertIsNone(self.ask(q,planner=lambda x:bad,early=False))
    def test_public_and_workflows(self):
        for q in ('Điểm chuẩn CNTT 2025?','Quy định học bổng của trường là gì?','Soạn email mời sinh viên 24020001 trao đổi học tập','Cô nên ưu tiên hỗ trợ những sinh viên nào trong lớp tuần này?','Xem hồ sơ sinh viên 24020001, ưu tiên trao đổi điều gì?','Mật khẩu của 24020001','Sửa điểm 24020001','GPA lớp K70-CNTT1?'):
            self.assertIsNone(self.ask(q),q);self.assertIsNone(self.ask(q,planner=lambda x:S.simple('overview'),early=False),q)
    def test_stale_and_unknown(self):
        r,p=self.ask('24020001 học hành thế nào?');self.r['students'][0]['drl']=99;self.assertIsNone(self.ask('em này học ra sao?',p));self.assertIsNone(self.ask('99999999 học ra sao?'))
    def test_read_only_and_dynamic(self):
        before=copy.deepcopy(self.r);r,p=self.ask('24020001 học hành thế nào?');self.assertEqual(before,self.r);self.r['students'][0]['gpa_semester']=3.97;r,p=self.ask('24020001 học hành thế nào?');self.assertIn('3,97',r['answer'])
