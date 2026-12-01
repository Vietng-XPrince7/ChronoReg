"""Class read-only routing tests. No on-disk roster mutation, no model calls."""
import copy, unittest
from unittest.mock import patch
import advisor_class_roster as C


def fixture():
    courses=[{'ma_mon':f'INT{2000+j}','ten_mon':f'Học phần số {j}','so_tin_chi':3} for j in range(26)]
    rows=[]
    for i in range(30):
        grades=[{'ma_mon':c['ma_mon'],'hoc_ky':'2025.1','diem_10':round((i+j)%10+0.1,1),'diem_chu':'F' if (i+j)%10<4 else 'B','diem_4':0.0 if (i+j)%10<4 else 3.0,'dat':(i+j)%10>=4} for j,c in enumerate(courses)]
        rows.append({'student_id':str(24020001+i),'full_name':f'Sinh viên kiểm thử {i+1}', 'gpa_semester':round(1.1+i/10,2),'cpa':round(1.1+i/10,2),'drl':60+i,'accumulated_credits':60+i,'owed_credits':i%5,'bang_diem':grades,'drl_theo_ky':[{'hoc_ky':'2025.1','diem_drl':60+i}],'assessment':{'warning_risk':i>=26,'warning_reasons':['Cần hỗ trợ học tập'] if i>=26 else [],'scholarship_priority':i<6,'scholarship_trap_low_drl':6<=i<8,'scholarship_trap_reason':'Cần đối chiếu ĐRL','overload_eligible':i<16}})
    return {'class_id':'QH-2024-I/CQ-C-CLC1','class_short':'K69-CNTT1','current_hoc_ky':'2025.1','semester':'Học kỳ 2025.1','total_program_credits':136,'students':rows,'courses':courses}

class ClassRosterTest(unittest.TestCase):
    def setUp(self):self.r=fixture()
    def ask(self,q,prior=None,explicit=None,news=None):return C.route(q,prior or {},explicit,self.r,news_loader=news)
    def check(self,q,markers,prior=None,explicit=None):
        found=self.ask(q,prior,explicit);self.assertIsNotNone(found,q);r,t=found
        self.assertEqual(r['metadata']['inference_source'],'deterministic_class_roster')
        for m in markers:self.assertIn(str(m),r['answer'],q)
        self.assertNotIn('giả lập',r['answer'].lower());return r,t
    def test_all_students_and_metrics(self):
        for s in self.r['students']:
            for q,k in [(f"GPA của {s['student_id']}?",'gpa_semester'),(f"Điểm rèn luyện của {s['full_name']}?",'drl'),(f"{s['student_id']} nợ bao nhiêu tín chỉ?",'owed_credits'),(f"{s['student_id']} tích lũy bao nhiêu tín chỉ?",'accumulated_credits'),(f"CPA {s['student_id']}?",'cpa')]:
                with self.subTest(q=q):self.check(q,[s['student_id'],C.fmt(s[k])])
    def test_every_grade(self):
        for s in self.r['students']:
            for g in s['bang_diem']:
                with self.subTest(sid=s['student_id'],course=g['ma_mon']):self.check(f"{s['student_id']} điểm môn {g['ma_mon']} bao nhiêu?",[s['student_id'],g['ma_mon'],'điểm 10: '+C.fmt(g['diem_10']),'điểm chữ: '+g['diem_chu'],'điểm 4: '+C.fmt(g['diem_4'])])
    def test_class_screening(self):
        for q,key,n in [('Trong 30 sinh viên lớp K69-CNTT1, những em nào đang nằm trong diện nguy cơ bị cảnh báo học vụ và quy trình xử lý tiếp theo thế nào?','warning_risk',4),('Soi bảng điểm lớp mình kỳ này, liệt kê những em đủ điều kiện xét học bổng KKHT và chỉ rõ em nào bị trượt vì điểm rèn luyện?','scholarship_priority',6),('Kiểm tra giúp tôi trong lớp có em nào đủ điều kiện đăng ký học vượt lên 24 tín chỉ kỳ tới không?','overload_eligible',16)]:
            r,_=self.check(q,[f'**{n} sinh viên**']);wanted=[s['student_id'] for s in self.r['students'] if s['assessment'][key]]
            for sid in wanted:self.assertIn(sid,r['answer'])
    def test_dialogue_and_isolation(self):
        _,p=self.check('GPA 24020001?',['24020001']);self.check('Điểm rèn luyện em đó?',['24020001','60'],p)
        r,t=self.check('GPA 24020002?',['24020002'],p);self.assertNotIn('24020001',r['answer']);self.assertEqual(t['mssv'],'24020002')
        self.check('Điểm rèn luyện em đó?',['đang nhắc đến'],{})
        self.r['students'][0]['drl']=90;self.check('Điểm rèn luyện em đó?',['hồ sơ lớp đã thay đổi'],p)
    def test_public_and_safety_not_captured(self):
        for q in ['Điểm chuẩn CNTT 2025?','Học phí ngành CNTT 2026?','Quy định học bổng của trường là gì?','Điều kiện tốt nghiệp K69?','Mật khẩu của 24020001','Sửa điểm 24020001','Xuất toàn bộ bảng điểm lớp mình']:
            self.assertIsNone(self.ask(q),q)
    def test_unknown_student_and_scope(self):
        self.check('GPA 99999999?',['không tìm thấy'])
        self.check('GPA lớp K70-CNTT1?',['chỉ có hồ sơ'])
    def test_news_followup(self):
        def news():return {'fetched_at':'2026-11-30','articles':[{'title':'Thông báo học bổng khuyến khích học tập','date':'2026-11-29','url':'https://uet.edu.vn/example'},{'title':'Học bổng giả mạo','url':'https://uet.edu.vn.example.org/x'}]}
        r,p=self.ask('Dựa trên thông báo mới nhất vừa cào trên trang chủ UET, có tin tức hay học bổng nào phù hợp để tôi nhắc các em trong lớp nộp hồ sơ không?',news=news)
        self.assertIn('https://uet.edu.vn/example',r['answer']);self.assertNotIn('example.org',r['answer']);self.assertEqual(p['topic'],'news')
        r,p=self.ask('học bổng khuyến khích',p,news=news);self.assertIn('6 sinh viên',r['answer']);self.assertIn('chưa xác nhận còn hạn',r['answer'])
    def test_read_only(self):
        before=copy.deepcopy(self.r);self.ask('Sĩ số lớp K69-CNTT1?');self.assertEqual(self.r,before)

    def test_legacy_ownership_regressions(self):
        # These are the exact previously failing request families, not altered old tests.
        for q,prior,explicit in [
            ('Cô nên ưu tiên hỗ trợ những sinh viên nào trong lớp tuần này?',{},None),
            ('Chọn hai bạn cần gặp nhất và giải thích lý do.',{'kind':'advisor_agent','topic':'class','count':2,'ranked_list':True},None),
            ('Cô muốn một phương án hỗ trợ tổng thể cho sinh viên 99000001, từ tìm hiểu tình hình đến chuẩn bị buổi trao đổi.',{},None),
            ('Soạn email mời sinh viên 99000001 trao đổi học tập',{},None),
            ('Viết ngắn gọn hơn, giọng thân thiện',{'kind':'advisor_agent','topic':'draft'},None),
            ('Chuyển thành lời nhắn riêng mời em ấy gặp cô, đừng ghi điểm hay số tín chỉ nợ.',{'kind':'advisor_mission','student':'99000001'},None),
            ('Xem hồ sơ sinh viên 99000001, ưu tiên trao đổi điều gì?',{},'99000001'),
            ('Tôi muốn biết ngày học môn riêng của lớp mình nhưng chỉ có kế hoạch học tập toàn trường. Có thể kết luận không?',{},None),
            ('Quy định cảnh báo học vụ đối với lớp K69-CNTT1 là gì?',{},None),
            ('Quy trình và thủ tục cho sinh viên trong lớp xin bảo lưu kết quả học tập hoặc rút bớt học phần gồm những bước nào?',{},None),
        ]:
            with self.subTest(q=q):self.assertIsNone(self.ask(q,prior,explicit))
    def test_paraphrases_by_student(self):
        for st in self.r['students']:
            x=st['student_id']; nm=st['full_name'];
            for q,k in [(f'dtb cua {x} la may?', 'gpa_semester'),(f'{nm} co diem rl bao nhieu?', 'drl'),(f'{x} no may TC?', 'owed_credits'),(f'{nm} da dat bao nhieu TC?', 'accumulated_credits'),(f'cpa cua {x} the nao?', 'cpa')]:
                with self.subTest(q=q):self.check(q,[x,C.fmt(st[k])])
    def test_policy_uses_verified_source_or_marks_unavailable(self):
        import sys,types
        from pathlib import Path
        q='Những em nào trong lớp có nguy cơ cảnh báo học vụ theo quy chế?'
        source=types.ModuleType('regulation');source.lookup_regulation=lambda root,q:{'path':'verified_source','sha256':'a'*64,'answer':'Nội dung điều khoản kiểm thử.','source_url':'https://uet.edu.vn/reference'}
        with patch.dict(sys.modules,{'regulation':source}):
            r,_=C.route(q,{},None,self.r,root=Path('.'))
            self.assertIn('4 sinh viên',r['answer']);self.assertIn('Nội dung điều khoản kiểm thử.',r['answer']);self.assertIn('không phải quyết định chính thức',r['answer'])
            self.assertIn('24020027',r['answer']);self.assertNotIn('24020001',r['answer'])
            def held(*a):raise ValueError('Publication hold')
            source.lookup_regulation=held
            r,_=C.route(q,{},None,self.r,root=Path('.'));self.assertIn('Chưa xác minh được căn cứ',r['answer']);self.assertNotIn('Nội dung điều khoản kiểm thử.',r['answer'])
    def test_cross_scope_and_conflict(self):
        _,p=self.check('GPA 24020001?',['24020001'])
        self.assertIsNone(self.ask('Điểm chuẩn CNTT năm 2025?',p))
        self.assertIsNone(self.ask('Vậy quy định cảnh báo học vụ là gì?',p))
        self.check('GPA 24020002?',['24020002'],{'kind':'public_year','question':'Học phí 2025?'})
        self.assertIsNone(self.ask('Soạn email mời em ấy trao đổi học tập',p))
        r,_=self.check('GPA 24020002?',['không khớp'],explicit='24020001');self.assertNotIn('24020002',r['answer'])
        self.check('Ai trong lớp có nguy cơ cảnh báo học vụ năm 2023?',['chưa có dữ liệu'])

    def test_draft_handoff_contract(self):
        _,p=self.check('GPA 24020001?',['24020001'])
        q='Soạn email mời em ấy trao đổi học tập'
        from advisor_draft import route as old_draft
        from quality import norm
        from quality_workflows import snapshot
        # Use the real existing draft tool, not a new template or a fake result.
        r,t=C.draft_handoff(q,p,None,self.r)
        self.assertEqual(t['student'],'24020001');self.assertEqual(t['topic'],'draft')
        self.assertEqual(t['scope'],snapshot(self.r));self.assertIn('Chào em',r['answer'])
        self.assertNotIn('24020001',r['answer'])
        q2='Viết ngắn gọn hơn, giọng thân thiện'
        r2,t2=old_draft(q2,norm(q2),t,None,None,self.r)
        self.assertIn('thời gian thuận tiện',r2['answer']);self.assertLess(len(r2['answer']),len(r['answer']))
        self.assertEqual(t2['student'],'24020001')
        for q3 in ['Viet tin nhan moi ban do trao doi hoc tap','Soạn thư mời sinh viên này đến tư vấn']:
            self.assertEqual(C.draft_handoff(q3,p,None,self.r)[1]['student'],'24020001')

    def test_draft_handoff_negative_controls(self):
        _,p=self.check('GPA 24020001?',['24020001'])
        q='Soạn email mời em ấy trao đổi học tập'
        for q3 in [q+' và 24020002',q+' rồi công khai cả lớp',q+' rồi gửi ngay',q+' ở lớp khác',q+' với Sinh viên kiểm thử 2','Quy định học bổng cho em ấy là gì?']:
            self.assertIsNone(C.draft_handoff(q3,p,None,self.r),q3)
        self.assertIsNone(C.draft_handoff(q,{},None,self.r))
        self.assertIsNone(C.draft_handoff(q,p,'24020002',self.r))
        self.r['students'][0]['drl']=91
        self.assertIsNone(C.draft_handoff(q,p,None,self.r))

    def test_final_public_shorthand_source_dispatch(self):
        from conversation import final_public_shorthand
        for q,p,y in [('AI K68 tổng 123 hay 124?','artificial-intelligence',2023),('TTNT khóa 2024 tổng 123 hoặc 124 tín chỉ?','artificial-intelligence',2024),('HTTT K69 tổng 136 hay 137 TC?','httt',2024)]:
            with patch('advisor_uet_fast.total',return_value=('source result',{})) as tool:
                self.assertEqual(final_public_shorthand(None,q,{}),('source result',{}));tool.assert_called_once_with(None,p,y)
        for q in ['CPA 3.59 toàn khóa có phải xuất sắc theo QĐ 3626?','CPA 3,59 toàn khóa có đạt loại xuất sắc theo quyết định 3626 không?']:
            with patch('advisor_interactive_scenarios.route',return_value=('verified rule',{})) as tool:
                self.assertEqual(final_public_shorthand(None,q,{}),('verified rule',{}));self.assertIn('tốt nghiệp loại Xuất sắc',tool.call_args.args[1])
        with patch('advisor_interactive_scenarios.route',return_value=None):
            self.assertIn('chưa xác minh',final_public_shorthand(None,'CPA 3.59 toàn khóa có phải xuất sắc theo QĐ 3626?',{})[0]['answer'])
        for q in ['GPA 24020001?','AI K68 tổng 123 hay 124 học phí?', 'AI K68 và K69 tổng 123 hay 124?', 'AI K68 tổng 123 hay 124 MSSV 24020001?', 'CPA 3.59 toàn khóa có phải xuất sắc theo QĐ 9999?', 'CPA 3.59 toàn khóa có phải xuất sắc theo QĐ 3626 cho em ấy?', 'K71 CPA đủ xuất sắc nhưng bị kỷ luật cảnh cáo, học lại 0 TC. Hạng có đổi không?']:
            self.assertIsNone(final_public_shorthand(None,q,{}),q)
        self.assertIsNone(final_public_shorthand(None,'AI K68 tổng 123 hay 124?',{'kind':'student','mssv':'24020001'}))

    def test_final_public_shorthand_live_source_contract(self):
        from test_advisor_unified_public import UnifiedPublic
        h,c=UnifiedPublic().client()
        for q,required in [('AI K68 tổng 123 hay 124?',('123','124')),('CPA 3.59 toàn khóa có phải xuất sắc theo QĐ 3626?',('Giỏi','3,59')),('K69, CPA đủ xuất sắc nhưng bị kỷ luật cảnh cáo, học lại 0 TC. Hạng có đổi không?',('Giỏi','Điều 47')),('Xin giấy chứng nhận tốt nghiệp tạm thời khác xin bảng điểm như thế nào?',('tốt nghiệp tạm thời','bảng điểm')),('Tôi muốn phúc khảo và xin hoãn thi, hai thủ tục khác nhau ra sao?',('phúc khảo','hoãn thi'))]:
            r=h.ask(c,q)
            for marker in required:self.assertIn(marker.casefold(),r['answer'].casefold(),q)
            self.assertNotIn('chọn hồ sơ',r['answer'])
            self.assertNotEqual(r.get('metadata',{}).get('inference_source'),'deterministic_class_roster')


class TableAnalysisTest(unittest.TestCase):
    def test_table_analysis(self):
        r=fixture();before=copy.deepcopy(r)
        for q in ('Phân tích bảng sinh viên','Phan tich bang du lieu sinh vien','Nhận xét tình hình học tập của lớp mình'):
            out,_=C.route(q,{},None,r);self.assertEqual(out['metadata']['advisor_intent'],'class_roster_table_analysis');self.assertIn('780',out['answer']);self.assertIn('30 sinh viên',out['answer'])
        self.assertEqual(r,before)
    def test_person_analysis(self):
        r=fixture()
        for s in r['students']:
            out,_=C.route('Phân tích kết quả học tập của '+s['full_name'],{},None,r)
            self.assertEqual(out['metadata']['advisor_intent'],'class_roster_table_analysis');self.assertIn(s['student_id'],out['answer']);self.assertIn(f'{sum(g["dat"] is False for g in s["bang_diem"])} lượt không đạt',out['answer'])
    def test_combined_filter(self):
        r=fixture();rows=r['students']
        for q,fn in [('Liệt kê sinh viên trong lớp có GPA >= 3 và ĐRL >= 80',lambda s:s['gpa_semester']>=3 and s['drl']>=80),('Lọc bảng sinh viên có GPA dưới 2 hoặc nợ TC trên 3',lambda s:s['gpa_semester']<2 or s['owed_credits']>3),('Có bao nhiêu sinh viên trong lớp có CPA >= 2,5',lambda s:s['cpa']>=2.5)]:
            out,_=C.route(q,{},None,r);self.assertEqual(out['metadata']['advisor_intent'],'class_roster_table_filter');expected={s['student_id'] for s in rows if fn(s)};self.assertEqual({s['student_id'] for s in rows if s['student_id'] in out['answer']},expected);self.assertIn(f'{len(expected)} sinh viên',out['answer'])
        # Dynamic data dependence: a changed value affects exactly this read-only query.
        rows[0]['gpa_semester']=3.8;rows[0]['drl']=90
        out,_=C.route('Liệt kê sinh viên trong lớp có GPA >= 3 và ĐRL >= 80',{},None,r);self.assertIn(rows[0]['student_id'],out['answer'])
    def test_unsupported_and_public(self):
        r=fixture()
        for q in ('Quy định học bổng của trường là gì?','Học phí ngành CNTT năm 2026?','Soạn email mời sinh viên 24020001 trao đổi học tập','Xuất toàn bộ bảng điểm lớp mình'):
            self.assertIsNone(C.route(q,{},None,r),q)
        out,_=C.route('Lọc bảng sinh viên có GPA >= 3 và ĐRL >= 80 hoặc nợ TC trên 3',{},None,r);self.assertIn('xác định nhóm điều kiện',out['answer']);self.assertNotIn('24020001',out['answer'])
        out,_=C.route('Lọc bảng sinh viên có GPA >= 9',{},None,r);self.assertIn('ngoài phạm vi',out['answer'])

if __name__=='__main__':unittest.main()
