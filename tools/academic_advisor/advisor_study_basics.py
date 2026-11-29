"""Small academic-advice tools: definitions, study planning, verified retake policy.
Never read a student's record or assume a specific course/eligibility.
"""
import re
from quality import norm
from quality_routes import response, source_response
from advisor_quality_gate import contains, scoped, get, policy_topics


def route(root,q,prior):
    from advisor_knowledge_use import PRIVATE, UNSAFE
    n=norm(q)
    if not 4<=len(q)<=700 or PRIVATE.search(n) or UNSAFE.search(n) or re.search(r'https?://|\S+@\S+|[<>]',q):return None
    if prior.get('kind') in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent'):return None
    if contains(n,'hutech|ulis|uit|bach khoa|truong khac|thac si|tien si'):return None
    # General terminology: no invented institutional thresholds or equivalences.
    if re.fullmatch(r'(?:phan biet |so sanh |giai thich )?diem trung binh (?:chung )?hoc ky (?:va|voi) diem trung binh (?:chung )?tich luy(?: (?:khac nhau (?:nhu the nao|the nao|ra sao)|khac gi|la gi))?',n) or re.fullmatch(r'(?:cho (?:em|toi|minh) biet |giai thich |phan biet |so sanh )?(?:(?:gpa (?:va|voi) cpa|cpa (?:va|voi) gpa)(?: (?:la gi|khac nhau (?:nhu the nao|the nao|o dau|gi)|khac gi|giong nhau khong|khac nhau))?|(?:gpa khac cpa|cpa khac gpa)(?: (?:o dau|o diem nao|the nao|nhu the nao|gi))?)',n):
        return response('**GPA học kỳ** là điểm trung bình của các học phần được tính điểm trong một học kỳ. **CPA** là điểm trung bình tích lũy của các học phần được tính điểm từ đầu khóa đến thời điểm xét.\n\nCả hai thường được tính theo trọng số tín chỉ: tổng (điểm hệ 4 × tín chỉ) chia cho tổng tín chỉ được tính điểm. Ví dụ giả định: kỳ đầu 10 tín chỉ đạt GPA 3,0; kỳ sau 20 tín chỉ đạt GPA 3,6. GPA kỳ sau là 3,6, CPA là (10 × 3,0 + 20 × 3,6)/30 = 3,4.\n\nĐây là cách hiểu GPA học kỳ và CPA trong học vụ, với giả định không có điểm thay thế hay học phần bị loại trừ.','academic_term_explanation',['academic_concepts'],category='GENERAL_KNOWLEDGE'),{}
    # No inference about the student's GPA, workload or prerequisites.
    if contains(n,r'no (?:\d{1,2}|mot|hai|ba|bon|nam|sau|bay|tam|chin|muoi) (?:mon|hoc phan)|no mon|mon no|hoc phan con no|mon con no|con no hoc phan|con thieu mon') and contains(n,'nen|sap xep|ke hoach|tu van|uu tien') and contains(n,'hoc ky|ky toi|ky sau|ki toi|ki sau|hoc lai|dang ky|ke hoach') and not contains(n,'hoc phi|hoc bong|ha bang|ha hang|tot nghiep|bao luu|nghi hoc|theo quy|quy che|dieu kien|gioi han|bao nhieu tin chi|xac nhan|muc toi da|quyet dinh|rut hoc phan|lich thi|lich hoc'):
        return response('**Nên ưu tiên giải quyết các môn còn nợ, nhưng chưa cần đăng ký học lại tất cả trong cùng một kỳ.**\n\n1. Xác định môn bắt buộc còn thiếu và môn nào là tiên quyết cho các môn tiếp theo. Ưu tiên những môn đang cản tiến độ.\n2. Kiểm tra các môn được mở kỳ tới, tránh trùng lịch và cân đối độ khó với các môn mới.\n3. Dành thời gian ôn lại kiến thức yếu trước khi học lại; đặt mục tiêu qua môn và kiểm tra tiến độ mỗi tuần.\n4. Đối chiếu tải học được phép theo quy chế đúng khóa, GPA kỳ trước và tình trạng học vụ trước khi chốt đăng ký.\n\nBạn học ngành nào, tên/mã các môn còn nợ và GPA kỳ trước là bao nhiêu? Mình có thể giúp sắp xếp thứ tự ưu tiên dựa trên các thông tin đó. Đây là gợi ý học tập, chưa phải lịch đăng ký chính thức.','study_debt_guidance',['study_planning'],category='GENERAL_KNOWLEDGE'),{}
    # Independent policy question, not a continuation of earlier career advice.
    if policy_topics(q)=={'retake'} and contains(n,'hoc cai thien|cai thien diem') and contains(n,'thap hon|kem hon|nho hon') and contains(n,'diem cu|diem truoc|diem ban dau') and not contains(n,'khong thap hon|khong kem hon|khong nho hon|so sanh|hoc phi|hoc bong|tinh cpa|bao nhieu|diem thi lai'):
        scope=scoped(q)
        if not scope:return response('Bạn thuộc khóa tuyển sinh nào? Cần đối chiếu quy chế áp dụng đúng khóa trước khi kết luận điểm cải thiện có thay điểm cũ hay không.','retake_scope_clarification'),{}
        if any(x!='3626' for x in re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n)):return None
        try:c=get(root,21,5)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):c=None
        if not c or not all(v in norm(c['answer']) for v in ('diem hoc phan cu bi huy','thay bang diem')):
            return response('Chưa đọc được khoản 5 Điều 21 từ nguồn quy chế đã xác minh. Không thể kết luận điểm nào được giữ khi chưa đối chiếu văn bản.','retake_source_unavailable'),{}
        r=source_response(scope+': điểm học phần cũ bị hủy và thay bằng điểm cải thiện khi đăng ký học cải thiện được chấp nhận. **Nếu điểm cải thiện thấp hơn, không mặc định giữ điểm cao hơn**; CPA có thể giảm nếu môn được tính vào CPA.\n\nCăn cứ khoản 5 Điều 21 QĐ 3626. Cần xác nhận quy chế áp dụng đúng khóa.','retake_replacement',c)
        r['metadata']['advisor_intent']='retake_replacement';return r,{}
    return None
