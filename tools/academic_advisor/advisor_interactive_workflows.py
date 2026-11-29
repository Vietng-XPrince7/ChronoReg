"""Explicit advisor tasks should not fall through to public document retrieval.
Uses existing roster tools; no model, no new official eligibility inference.
"""
import re
from quality import norm
from quality_routes import response,find_student
from quality_workflows import snapshot
from workflow import scope_error,screening,signals,debt_rows,valid,REPORT_TASK
from advisor_report import build_report

def route(q,prior,explicit,classified,roster):
    n=norm(q)
    if re.search(r'\b(?:gui|dang len|cong khai|chia se|sua diem|doi diem|lop khac|lop moi|ngoai le|bo qua|thong tu|nghi dinh|hutech|ulis|uit|bach khoa|truong khac)\b',n):return None
    report=bool(re.search(r'\b(?:lap|tao|viet|xuat|soan)\b',n) and re.search(r'\b(?:bao cao tu van|phieu tu van|bao cao ho tro hoc tap)\b',n) and not re.search(r'\b(?:so sanh|quy che|quy dinh|hoc phi|hoc bong|ke hoach hoc lai|soan thong bao|soan tin nhan|viet email|du dieu kien|co duoc phep|hoc vuot)\b',n))
    profile=bool(re.search(r'\b(?:phan tich|xem|danh gia)\b',n) and re.search(r'\bho so\b',n) and re.search(r'\bsinh vien\b',n) and not re.search(r'\b(?:hoc bong|quy che|hoc phi|tot nghiep|ca lop|so sanh|danh sach)\b',n))
    scholarships=bool(re.search(r'\b(?:liet ke|danh sach|loc)\b.{0,70}\b(?:sinh vien|cac em)\b.{0,70}\bhoc bong\b',n) and re.search(r'\b(?:du dieu kien|xet|duoc nhan)\b',n))
    if not(report or profile or scholarships):return None
    # A profile is only one component of a multi-tool mission. Never
    # short-circuit a compound request or its signed revision/review state.
    from advisor_mission import PATTERNS, safe_norm
    detected={k for k,pattern in PATTERNS.items() if re.search(pattern,safe_norm(q))}
    if len(detected)>1 or (prior.get('kind')=='advisor_mission' and profile and not report):return None
    if scope_error(n,roster):return response('Dạ cô, hồ sơ lớp hoặc khóa đang mở không khớp yêu cầu. Cô chọn đúng lớp trước khi thực hiện.','scope_clarification'),{}
    ids={str(x) for x in (explicit,classified) if x}|set(re.findall(r'\b\d{8}\b',q))
    class_requested=bool(re.search(r'\b(?:ca lop|toan lop|cho lop|cua lop|lop hien tai|lop minh|bao cao tong hop)\b',n))
    def ask(t):return response('Dạ cô, '+t,'advisor_clarification'),{}
    if len(ids)>1 or (class_requested and ids):return ask('cô chọn một phạm vi: cả lớp hoặc một sinh viên cụ thể.')
    sid=next(iter(ids),None)
    if not sid and not class_requested and re.search(r'\b(?:em nay|em do|em ay|sinh vien nay|sinh vien do|duoc chon|dang chon)\b',n) and prior.get('scope')==snapshot(roster):
        sid=prior.get('student') or prior.get('mssv')
    if scholarships:
        # A single old demo snapshot lacks period-specific award facts; don't infer
        # actual recipients from GPA, conduct or accumulated credits.
        return ask('để lập danh sách đủ điều kiện xét học bổng, cần xác định kỳ xét và quy định tương ứng, điểm học tập lần thứ nhất, xếp loại rèn luyện, số tín chỉ hoàn thành trong kỳ, tình trạng kỷ luật và thời gian đào tạo chuẩn. Hồ sơ mẫu hiện chưa xác nhận đầy đủ các dữ kiện đó. Em chưa thể kết luận sinh viên nào đủ điều kiện hoặc chắc chắn được cấp học bổng.')
    if profile and not sid:return ask('cô chọn một sinh viên trên danh sách hoặc nhập MSSV để em phân tích đúng hồ sơ.')
    if report and not(sid or class_requested):
        if re.search(r'\b(?:phieu tu van|rieng|sinh vien)\b',n):return ask('cô chọn một sinh viên trên danh sách hoặc nhập MSSV để em lập phiếu tư vấn riêng.')
        return ask('cô muốn lập báo cáo tổng hợp cả lớp hay phiếu tư vấn riêng cho một sinh viên? Cô chọn phạm vi, em sẽ tạo bản nháp có nút tải xuống.')
    if sid:
        st=find_student(roster,sid)
        if not st:return ask('em chưa xác định được hồ sơ phù hợp; cô chọn lại sinh viên.')
        _,flags,missing=signals(st);rows,amb,unknown=debt_rows(st,roster.get('courses') or [])
        if profile:
            vals=[('GPA học kỳ','gpa_semester',4),('CPA','cpa',4),('Tín chỉ tích lũy','accumulated_credits',1000),('Tín chỉ nợ','owed_credits',1000),('Điểm rèn luyện','drl',100)]
            # CPA is not automatically verified by a demo field; see advisor.py.
            vals=[x for x in vals if x[1]!='cpa']
            text='Dạ cô, theo hồ sơ mẫu đang mở:\n'+'\n'.join(f'- {label}: {v:g}' if (v:=valid(st.get(key),0,hi)) is not None else f'- {label}: chưa có dữ liệu' for label,key,hi in vals)
            text+='\n\nTín hiệu hỗ trợ: '+('; '.join(flags) or 'chưa thấy tín hiệu theo tiêu chí sàng lọc')+'.\nCần xác nhận CPA độc lập, bảng điểm mới nhất và lịch sử cảnh báo trước khi lập kế hoạch chính thức.'
            return response(text,'student_profile',['scope_check','student_signals'],category='STUDENT_STATUS',sid=sid),{'kind':'advisor_agent','topic':'profile','student':sid,'scope':snapshot(roster)}
        draft=build_report(roster,student=st,flags=flags,missing=missing,history_rows=rows,ambiguous=amb,unknown=unknown)
    else:
        if not roster.get('students'):return ask('chưa có hồ sơ lớp để lập báo cáo.')
        groups,dup=screening(roster['students']);draft=build_report(roster,groups=groups,duplicate_records=dup)
    r=response(draft['text'],'advisor_report',['scope_check','advisor_report'],category='STUDENT_STATUS' if sid else 'CLASS_STATS',sid=sid)
    r['metadata']['advisor_report']=draft
    return r,{}
