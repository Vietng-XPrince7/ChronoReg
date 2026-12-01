import unittest,copy
import advisor_roster_semantic as S
import advisor_roster_entities as E
from test_advisor_class_roster import fixture

class EntityAndScopeTests(unittest.TestCase):
    def setUp(self):
        self.r=fixture()
        for i,n in enumerate(('Sơn Tùng MTP','Nguyễn Hà Anh Tuấn','Trịnh Trần Phương Tuấn','MCK','BTS','Nguyễn Thị Lan','Trần Ngọc Lan')):
            self.r['students'][i]['full_name']=n
    def ask(self,q,p=None,early=True,planner=None):return S.route(q,p or {},None,self.r,early=early,planner=planner)
    def assert_people(self,q,ids,p=None):
        r,t=self.ask(q,p);self.assertEqual(set(__import__('re').findall(r'(?<!\d)\d{8}(?!\d)',r['answer'])),set(ids),q);return r,t
    def test_duplicate_and_switch(self):
        _,p=self.assert_people('Sơn Tùng MTP học hành như nào?',{'24020001'})
        _,p=self.assert_people('Em tuấn học hành như nào?',{'24020002','24020003'},p)
        self.assertNotIn('mssv',p)
        r,t=self.ask('em này GPA bao nhiêu?',p);self.assertEqual(t.get('candidate_ids'),['24020002','24020003']);self.assertNotIn('mssv',t)
        _,p=self.assert_people('Em phương tuấn học hành như nào?',{'24020003'},p)
        _,p=self.assert_people('em trịnh trần phương tuấn hc hanh nnao',{'24020003'},p)
        _,p=self.assert_people('Em MCK học hành như nào?',{'24020004'},p)
        _,p=self.assert_people('BTS học hành nnao',{'24020005'},p)
        self.assert_people('em này có được học bổng k',{'24020005'},p)
    def test_all_aliases_dynamic(self):
        a=E.aliases(self.r['students'])
        for term,expected in a.items():
            for form in ('Em '+term+' học hành thế nào?', 'GPA của '+term+'?'):
                actual,_=E.resolve(form,self.r['students']);self.assertEqual(set(actual),expected,form)
    def test_scope_switch(self):
        _,p=self.ask('Em BTS học hành thế nào?');_,p=self.ask('em này có được học bổng k',p)
        r,p=self.ask('lớp có bao nhiêu em',p);self.assertIn('30 sinh viên',r['answer']);self.assertNotIn('học bổng',r['answer']);self.assertNotIn('mssv',p)
        r,p=self.ask('lớp có bao nhiêu em xuất sắc',p);self.assertIn('phân nhóm theo GPA',r['answer'])
        r,p=self.ask('bao nhiêu em nữ',p);self.assertIn('chưa có trường giới tính',r['answer'])
    def test_unknown_not_previous(self):
        _,p=self.ask('Sơn Tùng MTP học hành thế nào?');r,t=self.ask('Em Nguyễn Hoàn Toàn Khác học hành thế nào?',p);self.assertNotIn('24020001',r['answer']);self.assertNotIn('mssv',t)
    def test_pair(self):
        self.assert_people('So sánh GPA của em phương tuấn và MCK?',{'24020003','24020004'})
    def test_untouched(self):
        before=copy.deepcopy(self.r);self.ask('Em Tuấn học hành thế nào?');self.assertEqual(self.r,before)
        for q in ('Quy định học bổng là gì?','Điểm chuẩn AI 2025?','Học phí ngành CNTT 2026?','Soạn email cho em Tuấn','Sửa điểm em Tuấn','Mật khẩu của em Tuấn'):
            self.assertIsNone(self.ask(q),q)

    def test_bare_and_mixed_refs(self):
        self.assert_people('Tuấn',{'24020002','24020003'})
        self.assert_people('Phương Tuấn',{'24020003'})
        self.assert_people('So sánh GPA của Phương Tuấn và 24020004?',{'24020003','24020004'})
        _,p=self.ask('Sơn Tùng MTP học hành thế nào?')
        r,t=self.ask('GPA của Nguyễn Văn Vô Danh?',p);self.assertNotIn('24020001',r['answer']);self.assertNotIn('mssv',t)
    def test_planner_operations_on_unseen_words(self):
        # Planner is injected here; live model quality is tested separately.
        for g in self.r['students'][0]['bang_diem'][:13]:g['hoc_ky']='2024.2';g['diem_10']=9.0
        for g in self.r['students'][0]['bang_diem'][13:]:g['diem_10']=5.0
        self.r['courses'][0]['ten_mon']='Trí tuệ nhân tạo'
        self.assertFalse(S.C.get_course('ai trong lop dang di xuong',self.r));self.assertTrue(S.C.get_course('diem mon ai',self.r))
        for q,op,markers in [('Thành tích của lớp tôi phân bố thành các nhóm ra sao?', 'distribution',['phân bố GPA','30/30']),('Học phần nào đang kéo kết quả chung của lớp mình xuống?','course_difficulty',['lượt không đạt','không đủ để kết luận']),('Những em trong lớp mình đang đi xuống so với kỳ liền trước?', 'decline',['1 sinh viên','24020001','không phải GPA'])]:
            a,t=self.ask(q,early=False,planner=lambda x:S.simple(op));self.assertEqual(a['metadata']['roster_plan_source'],'local_slm_typed')
            for marker in markers:self.assertIn(marker,a['answer'])
        r,t=self.ask('Em Phương Tuấn dạo này ổn không?',early=False,planner=lambda x:S.simple('performance'));self.assertIn('24020003',r['answer']);self.assertNotIn('24020001',r['answer'])
