"""Deterministic hypothetical credit-weighted GPA tool. No roster inference.
Only an explicit scenario with labeled inputs is accepted, not an eligibility ruling.
"""
from decimal import Decimal, ROUND_HALF_UP
import re
import unicodedata
from quality import norm

NUM=r'([+-]?\d{1,3}(?:[.,]\d{1,2})?)(?!\d|[.,]\d)'
FIELDS={
 'cpa':r'\b(?:cpa|gpa tích lũy|điểm trung bình tích lũy|điểm trung bình chung tích lũy)\s*(?:của mình|của em|của tôi)?\s*(?:hiện tại|ban đầu|đang là|đang|là)?\s*[:=]?\s*'+NUM,
 'earned':r'\b(?:đã tích lũy|tín chỉ tích lũy|tín chỉ đã tích lũy|số tín chỉ hiện tại)\s*[:=]?\s*'+NUM+r'(?:\s*tín chỉ)?',
 'new':r'\b(?:học thêm|tích lũy thêm|thêm|tín chỉ mới|số tín chỉ mới)\s*[:=]?\s*'+NUM+r'(?:\s*tín chỉ)?',
 'gpa':r'\b(?:gpa(?: kỳ tới| học kỳ tới| kỳ sau| học kỳ sau| mới| kỳ mới| học kỳ mới| dự kiến)|điểm trung bình kỳ tới)\s*[:=]?\s*'+NUM,
}
GOAL=r'\b(?:muốn lên cpa|nâng lên cpa|lên cpa|đạt cpa|mục tiêu cpa|cpa mục tiêu|cpa mong muốn|mục tiêu gpa tích lũy|gpa tích lũy mục tiêu|gpa tích lũy mong muốn)\s*[:=]?\s*'+NUM
TRIGGER=re.compile(r'\b(?:gia su|mo phong|what if|neu)\b')
EXAMPLE='Giả sử CPA hiện tại 2,50; đã tích lũy 60 tín chỉ; học thêm 15 tín chỉ; GPA kỳ tới 3,50. Tính CPA mới.'
GOAL_EXAMPLE='Mô phỏng CPA hiện tại 2,50; đã tích lũy 60 tín chỉ; học thêm 15 tín chỉ; CPA mục tiêu 2,80.'

def format_d(x,places=2):
    return str(x.quantize(Decimal('1').scaleb(-places),rounding=ROUND_HALF_UP)).replace('.',',')

def simulate(question):
    from advisor_query_language import normalize
    question=normalize(question)
    # Colloquial credit unit following an explicit number.
    question=re.sub(r"(?<=\d)\s+tín\b(?!\s+chỉ)"," tín chỉ",question,flags=re.I)
    q=norm(question)
    target_query=bool(re.search(r'\b(?:muon|nang|len|muc tieu)\b',q) and re.search(r'\b(?:gpa|cpa)\b',q) and re.search(r'\b(?:tin chi|gpa can|gpa ky)\b',q))
    projected=bool(re.search(r'\bcpa\b',q) and re.search(r'\bgpa\b',q) and re.search(r'\b(?:len|xuong|tang|giam|bao nhieu|thi sao|thay doi|tinh)\b',q))
    if not (TRIGGER.search(q) or target_query or projected or re.search(r'\b(?:tinh cpa|cpa moi|cpa se|cpa du kien|cpa con|cpa bao nhieu)\b',q)) or not re.search(r'\b(?:cpa|gpa tich luy|diem trung binh (?:chung )?tich luy)\b',q):return None
    # Only handle explicit calculations, not mixed administrative/eligibility queries.
    if re.search(r'\b(?:hoc bong|hoc phi|du dieu kien|tot nghiep|canh bao|buoc thoi hoc|chuyen nganh|bao luu|rut hoc phan|hoc vuot|ngoai le|hoc lai|hoc cai thien|cai thien diem|thay diem|thay the|khong dat|khong qua mon)\b',q):return None
    def incomplete(reason):
        return {'answer':reason+'\n\nĐể mô phỏng, bạn có thể nhập:\n'+EXAMPLE+'\nHoặc: '+GOAL_EXAMPLE+'\nChỉ dùng CPA tích lũy độc lập và số tín chỉ thực sự được tính vào CPA, không dùng GPA học kỳ thay CPA.', 'status':'needs_inputs','inputs':{}}
    # Goal phrase contains CPA too: remove it before parsing current CPA.
    # Preserve decimal punctuation; normalize common unaccented labels without touching numbers.
    def folded(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('đ','d')) if not unicodedata.combining(c))
    question=folded(question);goal_pattern=folded(GOAL)
    # Validate explicitly labelled quantities even when another input is absent.
    labelled_scores=re.findall(r'\b(?:cpa|gpa)(?: (?:hien tai|ky toi|ky sau|hoc ky toi|hoc ky sau|moi|du kien))?\s*[:=]?\s*'+NUM,question)
    if any(not 0<=Decimal(v.replace(',','.'))<=4 for v in labelled_scores):return incomplete('CPA và GPA phải nằm trong thang 0–4.')
    if re.search(r'(?<![\d.,])(?:0|[-−]\s*\d+)\s*(?:tin chi|tc)\s*(?:moi|them)\b',question):return incomplete('Số tín chỉ mới cần là số nguyên dương. Nếu không có tín chỉ mới được tính, phép tính tích lũy kỳ mới không áp dụng.')
    goals=re.findall(goal_pattern,question,re.I); rest=re.sub(goal_pattern,'',question,flags=re.I)
    if target_query and not goals:
        implicit=r'\b(?:muon nang len|muon len|nang len|nang cpa len|nang diem cpa len)\s*'+NUM
        goals=re.findall(implicit,rest,re.I);rest=re.sub(implicit,'',rest,flags=re.I)
    # Natural sentence forms: CPA X with N credits; next semester M credits at GPA Y.
    alternatives={
        'earned': r'\b(?:cpa|gpa tích lũy|điểm trung bình tích lũy|điểm trung bình chung tích lũy)\s*(?:của mình|của em|của tôi)?\s*(?:hiện tại|ban đầu|đang là|đang|là)?\s*[:=]?\s*[+-]?\d{1,3}(?:[.,]\d{1,2})?\s+(?:với|trên)\s+'+NUM+r'\s*(?:tín chỉ|tc)\b',
        'new': r'\b(?:kỳ tới|học kỳ tới|kỳ sau|học kỳ sau|kỳ mới)\s+(?:(?:học|tích lũy)\s+)?'+NUM+r'\s*(?:tín chỉ|tc)\b',
        'gpa': r'\b(?:kỳ tới|học kỳ tới|kỳ sau|học kỳ sau|kỳ mới)\s+(?:(?:học|tích lũy|thêm)\s+)?[+-]?\d{1,3}(?:[.,]\d{1,2})?\s*(?:tín chỉ|tc)\s+(?:và\s+)?(?:(?:đạt|có|với)\s+)?gpa\s*[:=]?\s*'+NUM,
    }
    values={}
    for key,pattern in FIELDS.items():
        matches=re.findall(folded(pattern),rest,re.I)
        if key in alternatives:matches+=re.findall(folded(alternatives[key]),rest,re.I)
        if key=='earned':
            matches+=re.findall(r'\b'+NUM+r'\s*(?:tin chi|tc)\s+(?:(?:da tich luy|da tinh|da duoc tinh|tinh vao|da tinh vao)\s+)?cpa\s*[:=]?\s*\d(?:[.,]\d+)?',rest,re.I)
            matches+=re.findall(r'\b(?:da tinh|da duoc tinh)\s*'+NUM+r'\s*(?:tin chi|tc)\s*(?:vao|cho)\s*cpa\b',rest,re.I)
        if key=='new':matches+=re.findall(r'\b(?:(?:chi\s+)?con\s+|(?:chi\s+)?trong\s+)'+NUM+r'\s*(?:tin chi|tc)\s+(?:moi|nua)\b',rest,re.I)
        if key=='gpa':
            matches+=re.findall(r'\b(?:hoc them|tich luy them|them)\s+\d+\s*(?:tin chi|tc)\s+(?:(?:dat|voi|co)\s+)?gpa\s*[:=]?\s*'+NUM,rest,re.I)
            matches+=re.findall(r'\b(?:hoc them|tich luy them|them)\s+\d+\s*(?:tin chi|tc)\s*[,;]?\s*(?:va\s+)?(?:dat|voi|co)\s+gpa\s*[:=]?\s*'+NUM,rest,re.I)
            matches+=re.findall(r'\b(?:hoc them|tich luy them|them)\s+[0-9]+\s*(?:tin chi|tc)(?:\s+hoan toan moi|\s+moi)?\s+(?:va\s+)?(?:voi|dat|co)\s+GPA\s*[:=]?\s*'+NUM,rest,re.I)
        matches=list(dict.fromkeys(Decimal(v.replace(',','.')) for v in matches))
        if len(matches)>1:return incomplete('Có nhiều giá trị cho cùng một trường. Hãy nhập một kịch bản tại một thời điểm.')
        if matches:values[key]=matches[0]
    if any(not 0<=values[k]<=4 for k in ('cpa','gpa','goal') if k in values):return incomplete('CPA và GPA phải nằm trong thang 0–4.')
    if any(values[k]!=values[k].to_integral_value() or not 1<=values[k]<=500 for k in ('earned','new') if k in values):return incomplete('Số tín chỉ cần là số nguyên dương, trong phạm vi 1–500.')
    if len(goals)>1:return incomplete('Có nhiều CPA mục tiêu; vui lòng chọn một mục tiêu.')
    if goals:values['goal']=Decimal(goals[0].replace(',','.'))
    if not {'cpa','earned','new'}.issubset(values) or not ('gpa' in values or 'goal' in values):return incomplete('Chưa đủ giả định để tính CPA mới hoặc GPA cần đạt. Bạn đã có bao nhiêu tín chỉ tính CPA và sẽ học thêm bao nhiêu tín chỉ mới?')
    if 'gpa' in values and 'goal' in values:return incomplete('Hãy chọn tính CPA mới từ GPA dự kiến hoặc tính GPA cần đạt từ CPA mục tiêu, không nhập cả hai.')
    if any(not 0<=values[k]<=4 for k in ('cpa','gpa','goal') if k in values):return incomplete('CPA và GPA phải nằm trong thang 0–4.')
    if any(values[k]!=values[k].to_integral_value() or not 1<=values[k]<=500 for k in ('earned','new')):return incomplete('Số tín chỉ cần là số nguyên dương, trong phạm vi 1–500.')
    c,n,m=values['cpa'],values['earned'],values['new'];total=n+m
    out={'inputs':{k:str(v) for k,v in values.items()},'status':'calculated'}
    lead=f'Với giả định GPA tích lũy (CPA) hiện tại {format_d(c)}, {int(n)} tín chỉ đã tính vào CPA và {int(m)} tín chỉ mới:'
    if 'gpa' in values:
        g=values['gpa'];result=(c*n+g*m)/total;out['projected_cpa']=str(result)
        calculation=f'GPA tích lũy (CPA) dự kiến = ({format_d(c)} × {int(n)} + {format_d(g)} × {int(m)}) / {int(total)} = {format_d(result)}.'
        advice='Bạn có thể dùng kết quả để đặt mục tiêu kỳ tới; kiểm tra từng học phần và giới hạn đăng ký trước khi chốt kế hoạch.'
    else:
        g=values['goal'];result=(g*total-c*n)/m;out['required_gpa']=str(result)
        calculation=f'GPA học kỳ cần đạt = ({format_d(g)} × {int(total)} − {format_d(c)} × {int(n)}) / {int(m)} = {format_d(result)}.'
        if result>4:advice='Mục tiêu này không đạt được trong kịch bản đã nhập vì GPA cần thiết vượt thang 4. Cần điều chỉnh mục tiêu hoặc xét thêm tín chỉ mới nếu thực sự còn có thể tích lũy.'
        elif result<=0:advice='Trong mô hình giả định này, mục tiêu không đòi hỏi GPA dương ở kỳ mới. Tuy nhiên, vẫn phải đạt yêu cầu học tập thực tế.'
        else:advice='Bạn nên cân nhắc độ khó và lịch mở lớp của các học phần; đây không phải kết quả đảm bảo.'
    out['answer']=lead+'\n\n'+calculation+'\n\n'+advice+'\n\nGiả định mọi tín chỉ mới đều được tính vào CPA theo trọng số tín chỉ, không thay thế điểm học lại, không loại trừ học phần và không xét quy tắc làm tròn riêng của trường. Đây là mô phỏng, không phải xác nhận học vụ.'
    return out
