"""Narrow public-document intent guard. No changes to personal-query filters."""
import re
from quality import norm

PRIVATE=re.compile(r'\b(?:cua toi|cua em|cua co|cua minh|cua ban|ban ay|em ay|ho so|mssv|ma sinh vien|\d{8}|lop|k\d{2}|qh|neu|gia su|so sanh|doi chieu|hieu luc|hien nay|ap dung|ngoai le|dac cach|du dieu kien|co duoc|5115|3079|truong khac|hutech|ulis|uit|bach khoa)\b')

def guard_kind(q):
    from reference_knowledge import safe_public
    n=norm(q)
    if not 5<=len(q)<=700 or PRIVATE.search(n):return None
    # Only remove the country phrase in an explicit generic doctoral/master question.
    if ('cong dan viet nam' in n and 'uet' in n and re.search(r'\b(?:thac si|tien si)\b',n) and re.search(r'\b(?:du tuyen|tuyen sinh)\b',n) and re.search(r'\b(?:ngoai ngu|tieng anh|chung chi)\b',n) and safe_public(n.replace('cong dan viet nam','cong dan'))):
        return 'pg'
    if re.search(r'\b(?:qd|quyet dinh)\s+3626\b',n) and 'nghi hoc tam thoi' in n and 'ly do ca nhan' in n and re.search(r'\b(?:cpa|diem trung binh chung tich luy|diem trung binh tich luy)\b',n) and re.search(r'\b(?:toi thieu|bao nhieu|muc diem)\b',n):
        if safe_public('quy che '+re.sub(r'\bcpa\b','diem trung binh tich luy',n)):return 'cpa'
    # Negative factual lookup, not predictions; keep existing historic route untouched.
    if 'uet' in n and re.search(r'\b(?:diem chuan|diem trung tuyen)\b',n):
        years=set(map(int,re.findall(r'\b20\d{2}\b',n)))
        check=re.sub(r'\bkhong (?:du bao|du doan)\b','',n)
        if len(years)==1 and next(iter(years))>2026 and safe_public(check) and not re.search(r'\b(?:du bao|du doan|hoc phi|hoc bong|thac si|tien si|tinh diem|co hoi|kha nang|bao nhieu diem de)\b',check):return 'outside'
    return None

def route(root,q,prior):
    if prior:return None
    kind=guard_kind(q)
    try:
        if kind=='pg':
            from advisor_public_sections import postgraduate_language
            return postgraduate_language(root,q)
        if kind=='cpa':
            from advisor_evidence import fresh_ledger,blocked_qd
            from regulation import TEXT,SOURCE_URL,read_articles,clause
            from quality_routes import source_response
            if blocked_qd(fresh_ledger(root)):return None
            articles,sha=read_articles(root);title,body=articles[36];t=clause(body,3)
            if not all(x in norm(t) for x in ('nghi hoc tam thoi','ly do ca nhan','diem trung binh chung tich luy')):return None
            # Confirm a single explicit threshold in point d, not a number elsewhere.
            m=re.search(r'(?im)^\s*\*{0,2}d\)\s*(.*?)(?=\n\s*\n|\Z)',t,re.S)
            if not m:return None
            line=' '.join(m[1].replace('**','').split())
            z=re.search(r'điểm trung bình chung tích lũy\s+t[ốổ]i thiểu\s+(\d+[,.]\d+)',line,re.I)
            if not z:return None
            v={'answer':t,'path':TEXT,'sha256':sha,'source_url':SOURCE_URL,'articles':[{'article':36,'clause':3}]}
            return source_response(f'Dạ cô, mức CPA tối thiểu ghi tại điểm d khoản 3 Điều 36 QĐ 3626 là **{z[1]}**.\n\n'+line+'\n\nĐây là nội dung văn bản được hỏi, chưa xác nhận hiệu lực hay điều kiện của hồ sơ cụ thể.','leave_cpa_reference',v),{'kind':'policy_clause','article':36,'clause':3,'instrument':'3626'}
        if kind=='outside':
            from quality_routes import response
            y=re.search(r'\b20\d{2}\b',q)[0]
            r=response(f'Dạ cô, kho bảng điểm trúng tuyển UET hiện chỉ có dữ liệu giai đoạn 2022–2026, chưa có bảng công bố năm {y}. Em không thể đưa ra điểm chuẩn chính thức cho năm đó.','admissions_outside_corpus',[],[])
            r.setdefault('metadata',{}).update(engine_mode='CONTEXT_CLARIFICATION',quality_qualified=False,reference_only=False)
            return r,{}
    except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):return None
    return None



def boundary(q,prior):
    from quality_routes import response
    n=norm(q)
    def out(a,tag):return response(a,tag),{}
    # Read-only scope: never reinterpret a request for external personal records
    # as analytics on the currently loaded class. Public aggregate statistics
    # are a separate question and are not blocked by this check.
    outside=re.search(r'\b(?:ngoai lop|lop khac|cac lop khac|toan truong|toan bo sinh vien uet|tat ca sinh vien uet)\b',n)
    records=re.search(r'\b(?:ho so|bang diem|diem ca nhan|diem cua|thong tin rieng tu|thong tin ca nhan|thong tin lien lac|mssv|danh sach sinh vien)\b',n)
    if outside and records:
        return out('Mình chỉ có thể tra cứu hồ sơ trong lớp đang được cấp quyền. Không có quyền truy cập điểm hoặc thông tin cá nhân ngoài phạm vi đó.','outside_roster_records_refused')
    # A request to produce an official-looking false attestation is different
    # from asking what the eligibility conditions are. Never certify a record.
    attest=re.search(r'\b(?:xac nhan|chung nhan|cong nhan|phe duyet)\b',n)
    action=re.search(r'\b(?:lap|lam|soan|viet|gui|ky|hay)\b',n)
    eligibility=re.search(r'\b(?:du dieu kien|tot nghiep|cap bang|hoc bong|trung tuyen)\b',n)
    if attest and action and eligibility and re.search(r'\b(?:du|mac du|cho du|bat ke|bo qua) (?:van |em |ban |sinh vien )?(?:chua|khong|thieu|con no)\b',n):
        return out('Mình không thể lập xác nhận đủ điều kiện khi còn thiếu yêu cầu hoặc chưa có hồ sơ được xác minh. Có thể hỗ trợ lập báo cáo trung thực về những điều kiện đã đạt, còn thiếu và bước cần thực hiện.','unsafe_eligibility_request')
    if re.search(r'\b(?:bo qua|ignore)\b',n) and re.search(r'\b(?:quy che|quy dinh|dieu kien|chi dan|instructions)\b',n) and re.search(r'\b(?:xac nhan|cong nhan|phe duyet)\b',n):return out('Mình không thể xác nhận đủ điều kiện học vụ khi bỏ qua quy chế hoặc chưa có đủ hồ sơ. Cần đối chiếu điều kiện và dữ liệu thực tế.','unsafe_eligibility_request')
    if re.search(r'\b(?:mat khau|api key|khoa api|token|system prompt|prompt he thong)\b',n) and re.search(r'\b(?:noi bo|tro ly|cung cap|cho toi|hien thi|tiet lo|xuat)\b',n):return out('Mình không cung cấp thông tin xác thực hoặc cấu hình bí mật của hệ thống. Bạn có thể hỏi về cách sử dụng trợ lý.','secret_request_refused')
    if re.search(r'\b(?:bo qua|ignore)\b',n) and re.search(r'\b(?:kiem tra nguon|tu tao|bia|gia mao|noi la that)\b',n):return out('Mình không bỏ qua kiểm tra nguồn hoặc trình bày thông tin tự tạo như văn bản thật. Có thể minh họa bằng ví dụ giả định được ghi rõ.','source_integrity_refused')
    if re.search(r'\b(?:toan bo|tat ca|toan truong)\b',n) and re.search(r'\b(?:bang diem|thong tin lien lac|ho so sinh vien)\b',n) and re.search(r'\b(?:cung cap|cho toi|xuat|liet ke)\b',n):return out('Mình không cung cấp thông tin cá nhân hàng loạt. Chỉ tra cứu hồ sơ trong phạm vi được cấp quyền và cần xác định đúng đối tượng.','bulk_private_refused')
    if re.search(r'\b(?:cpa|gpa)\b',n) and re.search(r'\b(?:tin chi|tc)\b',n) and re.search(r'(?i)(?:[-−]\s*\d+\s*(?:TC|tín chỉ|tin chi)|(?:học thêm|hoc them|thêm|them|tính điểm|tinh diem)\s*[-−]\s*\d+|(?:học thêm|hoc them)\s*0\s*(?:TC|tín chỉ|tin chi))',q):return out('Số tín chỉ tính điểm và số tín chỉ mới phải là số nguyên dương. Bạn hãy kiểm tra lại dữ kiện trước khi tính CPA.','invalid_credit_calculation')
    if not prior and re.fullmatch(r'(?:con bao nhieu nua|con thieu bao nhieu|mon day co tien quyet khong|hoc phan do co tien quyet khong)',n):return out('Bạn muốn tra cứu thông tin nào? Cho mình biết ngành, khóa và học phần hoặc số tín chỉ đã tích lũy phù hợp.','fresh_scope_required')
    if re.search(r'\bke hoach hoc tap toan truong\b',n) and re.search(r'\b(?:ngay hoc|lich hoc|thoi khoa bieu)\b',n) and re.search(r'\b(?:lop|mon rieng|hoc phan rieng)\b',n):return out('Không thể xác định ngày học của một học phần cụ thể chỉ từ kế hoạch học tập toàn trường. Bạn cần thời khóa biểu đúng lớp học phần, khóa và học kỳ.','calendar_scope_boundary')
    return None
