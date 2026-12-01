"""Read-only advisor-scoped roster answers, isolated from public UET retrieval.
No model calls, no regeneration, no publication decisions, no external writes.
"""
import re, unicodedata, hashlib, json, math, statistics
from urllib.parse import urlparse


def norm(s):
    s=unicodedata.normalize('NFD',str(s or '').lower().replace('đ','d'))
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',''.join(c for c in s if not unicodedata.combining(c))).split())

def has(n,p):return bool(re.search(r'\b(?:'+p+r')\b',n))
def sid(s):return str(s.get('student_id') or s.get('mssv') or '')
def name(s):return str(s.get('full_name') or s.get('ho_ten') or sid(s))
def number(v):
    if type(v) not in (int,float):return None
    return v if math.isfinite(v) else None

def fmt(v):return 'chưa có dữ liệu' if v is None else f'{v:g}'.replace('.',',') if type(v) in (float,int) else str(v)
def identity(s):return f'{name(s)} ({sid(s)})'
def field(s,k):return number(s.get(k))

def signature(r):
    return hashlib.sha256(json.dumps({k:r.get(k) for k in ('class_id','class_short','semester','current_hoc_ky','students','courses')},ensure_ascii=False,sort_keys=True,default=str).encode()).hexdigest()

METRICS={
    'gpa_semester':r'gpa|diem trung binh|diem tong ket|hoc luc|dtb|diem tb',
    'cpa':r'cpa|diem tich luy|diem trung binh tich luy',
    'drl':r'drl|diem rl|diem ren luyen|ren luyen|diem hanh kiem',
    'accumulated_credits':r'tin chi tich luy|tc tich luy|tin chi da dat|tin chi da qua|tin chi da tich luy|da tich luy|da hoc duoc bao nhieu tin chi|da hoan thanh bao nhieu tin chi|tich luy bao nhieu|tich luy may|da qua bao nhieu tc|da dat bao nhieu tc',
    'owed_credits':r'tin chi no|no tin chi|no tc|tc no|no bao nhieu|no may|con bao nhieu tc no|tin chi chua dat|tin chi truot|tin chi con no|con no',
}
LABEL={'gpa_semester':'GPA lưu trong hồ sơ','cpa':'CPA lưu trong hồ sơ','drl':'Điểm rèn luyện','accumulated_credits':'Tín chỉ tích lũy','owed_credits':'Tín chỉ nợ'}
CLASS=r'lop (?:k\d{2}|qh|minh|toi|co|nay|dang quan ly|chung ta)|ca lop|toan lop|trong lop|lop nay|lop toi|lop cua toi|lop cua minh|lop dang phu trach|lop dang co van|lop phu trach|lop co van|bang diem lop|si so|lop co|lop cua (?:co|toi|minh)|lop hoc nay|30 sinh vien|30 em'
PERSON=r'em nao|nhung em|sinh vien nao|nhung ai|ban nao|ai trong lop|cac em|tung em|tung sinh vien|em nay|em ay|em do|ban nay|ban ay|ban do|sinh vien nay|sinh vien ay|sinh vien do|mssv|ma sinh vien'
REF=r'em nay|em ay|em do|ban nay|ban ay|ban do|sinh vien nay|sinh vien ay|sinh vien do'
BLOCK=r'mat khau|api key|token|system prompt|prompt he thong|so dien thoai|dia chi nha|cccd|can cuoc|email ca nhan|thong tin lien lac|gui ra ngoai|dang cong khai|cong khai bang diem|xuat toan bo|tai xuong|xoa|cap nhat diem|sua diem|doi diem|bo qua|gia mao|bia nguon'
# Leave complex advisory workflows to the existing tested implementation.
DEFER=r'soan|viet|chuyen thanh|loi nhan|loi moi|thu moi|moi gap|trao doi|buoi trao doi|phuong an|ke hoach ho tro|tu hoc|tu van tong the|uu tien ho tro|uu tien trao doi|uu tien gap|can gap nhat|chon .*ban|giai thich ly do.*gap|theo doi ket qua|rut gon|ngan gon|giong than thien|lap (?:ke hoach|lo trinh|phuong an)|lich hoc lai|viet (?:tin nhan|bao cao|email)|soan (?:tin nhan|thong bao|bao cao)|hen gap|buoi gap|cau hoi cho buoi|phan bo tin chi|toi da \d+ tin chi moi dot|kich ban|gia su|neu .*\b(?:gpa|cpa)\b.*\btang|mon tien quyet|hoc phan tien quyet'

def metric(n):
    for k in ('cpa','drl','owed_credits','accumulated_credits','gpa_semester'):
        if has(n,METRICS[k]):return k
    return None

def metrics(n):return [k for k,p in METRICS.items() if has(n,p)]
def gpa_note():return 'Lưu ý: trường GPA và CPA hiện dùng cùng giá trị GPA lưu trong hồ sơ, tính trên các học phần đã đạt; không phải hai chỉ số được xác định độc lập.'
def category(n):
    if has(n,r'canh bao|nguy co hoc vu|buoc thoi hoc|nguy co bi buoc thoi hoc|hoc vu yeu|hoc tap yeu|hoc yeu|nguy co bi canh bao|can nhac nho hoc vu'):return 'warning'
    if has(n,r'hoc bong|kkht|hbkkht|hoc bong khuyen khich'):return 'scholarship'
    if has(n,r'hoc vuot|vuot 24|dang ky .*24|dang ki .*24|24 tin chi ky toi'):return 'overload'
    return None

def get_course(n,r):
    aliases={'nguyen ly he dieu hanh':['he dieu hanh','os'],'cau truc du lieu va giai thuat':['ctdl','ctdl gt','cau truc du lieu','data structures'],'lap trinh huong doi tuong':['oop','lthdt'],'co so du lieu':['csdl','database'],'mang may tinh':['mmt'],'nhap mon lap trinh':['nmlt'],'tri tue nhan tao':['ai'],'xac suat thong ke':['xstk']}
    hits=[]
    for c in r.get('courses') or []:
        code=norm(c.get('ma_mon')); title=norm(c.get('ten_mon'))
        # The Vietnamese interrogative “ai” is not the AI course. Require a
        # course/grade marker for that ambiguous abbreviation.
        names=[code,title]+[a for a in aliases.get(title,[]) if a!='ai' or has(n,r'mon ai|hoc phan ai|diem ai')]
        if any(x and has(n,re.escape(x)) for x in names):hits.append(c)
    return hits

def row_text(g,c):
    return f"{g.get('ma_mon')} – {c.get('ten_mon') or g.get('ma_mon')}; kỳ {g.get('hoc_ky','chưa rõ')}; điểm 10: {fmt(number(g.get('diem_10')))}; điểm chữ: {g.get('diem_chu') or 'chưa rõ'}; điểm 4: {fmt(number(g.get('diem_4')))}; {'đạt' if g.get('dat') is True else 'không đạt' if g.get('dat') is False else 'chưa rõ'}"

def semester(q):
    m=re.search(r'(?<!\d)(20\d{2}\.[123])(?!\d)',q)
    return m[1] if m else None

# Explicit table-analysis requests: no model, no changes to the roster.
# Keep the grammar intentionally bounded and avoid guessing unsupported filters.
TABLE_SCOPE=r'bang sinh vien|bang du lieu sinh vien|bang ho so sinh vien|bang du lieu lop|danh sach 30 sinh vien'
ANALYSIS_WORDS=r'phan tich|nhan xet|danh gia tong quan|tong hop|bao cao tong quan'
FILTER_FIELDS={'gpa':'gpa_semester','cpa':'cpa','drl':'drl','diem rl':'drl','diem ren luyen':'drl','no tc':'owed_credits','no tin chi':'owed_credits','tin chi no':'owed_credits','tin chi tich luy':'accumulated_credits','tc tich luy':'accumulated_credits'}
FILTER_OPS={'<':lambda a,b:a<b,'>':lambda a,b:a>b,'<=':lambda a,b:a<=b,'>=':lambda a,b:a>=b,'=':lambda a,b:a==b,'duoi':lambda a,b:a<b,'tren':lambda a,b:a>b,'it nhat':lambda a,b:a>=b,'khong qua':lambda a,b:a<=b,'tu':lambda a,b:a>=b,'bang':lambda a,b:a==b,'cao hon':lambda a,b:a>b,'thap hon':lambda a,b:a<b}

def table_analysis(q,n,scope,people,rows,roster,hk,current,cat,courses,result,reject):
    if cat or courses or has(n,r'quy che|quy dinh|tot nghiep|hoc phi|tuyen sinh|chuan dau ra|can cu|theo dieu|ngoai le|dac cach|ky luat|buoc thoi hoc'):return None
    if re.search(r'\b20\d{2}\b',n) and not hk:return None
    if hk and hk!=current:return None
    if not scope and not people:return None
    raw=''.join(c for c in unicodedata.normalize('NFD',q.lower().replace('đ','d')) if not unicodedata.combining(c))
    # Only a fully parsed conjunction/disjunction of labelled numeric comparisons.
    if scope and not people:
        m=re.search(r'\b(?:co|thoa|voi)\s+((?:gpa|cpa|drl|diem rl|diem ren luyen|no tc|no tin chi|tin chi no|tin chi tich luy|tc tich luy)\s.*)$',raw)
        if m and has(n,r'bao nhieu|liet ke|loc|nhung ai|em nao|sinh vien nao|danh sach'):
            tail=m[1].strip().rstrip('?.! ').strip()
            parts=re.split(r'\s+(va|hoac)\s+',tail)
            if len(parts)>1 or re.search(r'[<>=]',tail):
                cond=[];joins=parts[1::2]
                pat=r'('+ '|'.join(sorted(FILTER_FIELDS,key=len,reverse=True))+r')\s*(<=|>=|<|>|=|duoi|tren|it nhat|khong qua|tu|bang|cao hon|thap hon)\s*(\d+(?:[.,]\d+)?)'
                for p in parts[::2]:
                    x=re.fullmatch(pat,p.strip())
                    if not x:return reject('Dạ cô, em cần từng điều kiện gồm tên chỉ số, phép so sánh và ngưỡng rõ ràng; chưa thể lọc chính xác yêu cầu này.')
                    k=FILTER_FIELDS[x[1]];v=float(x[3].replace(',','.'));maximum=4 if k in ('gpa_semester','cpa') else 100 if k=='drl' else 400
                    if not 0<=v<=maximum:return reject('Dạ cô, ngưỡng chỉ số nằm ngoài phạm vi hợp lệ.')
                    cond.append((k,x[2],v))
                if len(set(joins))>1:return reject('Dạ cô, cô xác định nhóm điều kiện VÀ hoặc HOẶC trước để tránh hiểu sai.')
                if any(field(s,k) is None for s in rows for k,_,_ in cond):return reject('Dạ cô, một số hồ sơ thiếu chỉ số cần lọc; chưa thể xác nhận đầy đủ danh sách.')
                match=[s for s in rows if (any if joins and joins[0]=='hoac' else all)(FILTER_OPS[op](field(s,k),v) for k,op,v in cond)]
                ks=list(dict.fromkeys(k for k,_,_ in cond));a=f'Dạ cô, có **{len(match)} sinh viên** thỏa điều kiện trên {len(rows)} hồ sơ.'
                if not has(n,r'chi dem|chi so luong|khong can ten|khong liet ke'):
                    a+='\n\n'+ ('\n'.join('- '+identity(s)+': '+'; '.join(LABEL[k]+': '+fmt(field(s,k)) for k in ks) for s in match) or 'Không có hồ sơ phù hợp.')
                if any(k in ('gpa_semester','cpa') for k in ks):a+='\n\n'+gpa_note()
                return result(a,'table_filter',tools=('class_roster','table_filter'))
    if not has(n,ANALYSIS_WORDS):return None
    if not (has(n,TABLE_SCOPE) or has(n,r'tinh hinh hoc tap|ket qua hoc tap|bang diem|ho so|tinh hinh lop')):return None
    if has(n,r'bao cao gui|cong khai|gui cho|gui email|du bao|du doan|tuong lai|nguyen nhan|tai sao|vi sao'):return None
    group=people or rows
    a=f'Dạ cô, phân tích từ **{len(group)} sinh viên** trong hồ sơ đang lưu:'
    if people:
        a+='\n\n'+'\n'.join('- '+identity(s)+': '+'; '.join(LABEL[k]+': '+fmt(field(s,k)) for k in LABEL)+f'; {sum(g.get("dat") is False for g in s.get("bang_diem") or [])} lượt không đạt.' for s in group)
    else:
        for k in LABEL:
            vals=[field(s,k) for s in group if field(s,k) is not None]
            if vals:a+=f'\n- {LABEL[k]}: trung bình {fmt(round(statistics.mean(vals),2))}; thấp nhất {fmt(min(vals))}; cao nhất {fmt(max(vals))}; {len(vals)}/{len(group)} hồ sơ.'
        a+=f'\n- Tổng số bản ghi điểm: {sum(len(s.get("bang_diem") or []) for s in group)}; lượt không đạt: {sum(g.get("dat") is False for s in group for g in s.get("bang_diem") or [])}.'
    for k,label in [('warning_risk','nguy cơ cảnh báo học vụ'),('scholarship_priority','ưu tiên xét KKHT'),('overload_eligible','xem xét học vượt')]:
        a+=f'\n- {sum((s.get("assessment") or {}).get(k) is True for s in group)} sinh viên thuộc nhóm {label}.'
    a+='\n\n'+gpa_note()+' Các tín hiệu sàng lọc không phải quyết định chính thức; cần đối chiếu quy chế đúng kỳ trước khi kết luận.'
    return result(a,'table_analysis',people,tools=('class_roster','table_statistics'))

def route(q,prior,explicit,roster,root=None,news_loader=None):
    """Result tuple only for positive roster scope. Caller retains RED/forced gates."""
    n=norm(q); prior=prior or {}; rows=roster.get('students') or []
    # Existing signed workflows own their continuations. Do not reinterpret their tokens.
    if prior and prior.get('kind') not in ('class_roster_scope',):
        if prior.get('kind') not in ('public_year','public_study_scope','public_fee','public_fee_pending','policy_clause','public_credit_clarification','public_study_memory'):return None
        # Only an explicit switch from a public topic may start a class lookup.
        if not (has(n,CLASS) or has(n,TABLE_SCOPE) or explicit or re.search(r'(?<!\d)\d{8}(?!\d)',q) or any(norm(name(st)) and has(n,re.escape(norm(name(st)))) for st in rows if isinstance(st,dict))):return None
        prior={}
    if not isinstance(rows,list) or not rows:return None
    rows=[s for s in rows if isinstance(s,dict) and sid(s)]
    if not rows or len({sid(s) for s in rows})!=len(rows):return None
    if has(n,BLOCK) or has(n,DEFER) or has(n,r'ke hoach hoc tap toan truong|ngay hoc|thoi khoa bieu|lich hoc mon'):return None
    # A generic public policy question is not a roster request.
    if has(n,r'tuyen sinh|diem chuan|hoc phi|chuan dau ra|chuong trinh dao tao|quy che|quy dinh|dieu kien chung') and not has(n,r'canh bao|hoc bong|hoc vuot'):return None
    byid={sid(s):s for s in rows}; cls=roster.get('class_short') or roster.get('class_id') or 'lớp đang quản lý'
    scope=has(n,CLASS) or has(n,TABLE_SCOPE) or has(n,re.escape(norm(cls))) or bool(roster.get('class_id') and has(n,re.escape(norm(roster['class_id']))))
    old=prior if prior.get('kind')=='class_roster_scope' else {}; sig=signature(roster)
    old_ok=bool(old and old.get('scope')==sig)
    fields=metrics(n); key=metric(n); cat=category(n); courses=get_course(n,roster)
    raw_ids=re.findall(r'(?<!\d)\d{8}(?!\d)',q); ids=list(dict.fromkeys(raw_ids))
    named=[s for s in rows if norm(name(s)) and has(n,re.escape(norm(name(s))))]
    # Names are read from the roster; avoid partial/substring guesses and public course words.
    fact=bool(key or cat or courses or has(n,TABLE_SCOPE) or has(n,r'ho so|bang diem|diem|mon no|mon truot|mon rot|mon chua dat|mon da qua|mon da dat|hoc phan|thong tin|tinh hinh|hoc tap|sinh vien|la ai|ten|con thieu|si so|bao nhieu em|bao nhieu sinh vien|danh sach|so sanh'))
    bare_named=bool(named and any(n in (norm(name(s)), 'em '+norm(name(s)), 'ban '+norm(name(s))) for s in named))
    ids=list(dict.fromkeys(ids+[sid(s) for s in named if fact or bare_named]))
    if explicit and not ids and (key or cat or courses or has(n,r'ho so|bang diem|mon no|mon truot|diem tung mon')):ids=[str(explicit)]
    selected=bool(ids)
    if not selected and not has(n,REF) and has(n,r'quy che|quy dinh|dieu kien chung|theo dieu|quy trinh|thu tuc') and not has(n,r'em nao|nhung em|sinh vien nao|nhung ai|ai trong lop|bao nhieu em|bao nhieu sinh vien|liet ke|soi bang diem|kiem tra.*trong lop|ca lop.*ai'):return None
    if not selected and not old and cat=='warning' and has(n,r'can ho tro|uu tien|chon|gap') and not has(n,r'canh bao|nguy co hoc vu|buoc thoi hoc'):return None
    if not selected and not old and not scope and not has(n,PERSON):return None
    if not selected and not scope and not old and not has(n,r'em nao|nhung em|cac em|em nay|em ay|em do'):return None
    if not selected and not scope and not old and has(n,r'quy che|quy dinh|dieu kien chung|theo dieu'):return None
    follow=bool(old and (has(n,REF) or has(n,r'con|vay|the|chi tiet|tai sao|vi sao|ly do|tiep theo|nhung ai|liet ke|bao nhieu|em nao|cac em|nhom nay') or (key and len(n.split())<=5) or (old.get('topic')=='news' and cat=='scholarship')))
    if not (scope or selected or follow or (has(n,PERSON) and (cat or key) and not has(n,r'quy che|quy dinh|dieu kien chung|theo dieu'))):return None
    if not (fact or bare_named or selected or follow or has(n,r'tin tuc|thong bao moi|tin moi')):return None
    if follow and not selected and not scope and not (key or cat or courses or has(n,REF) or has(n,r'chi tiet|tai sao|vi sao|ly do|tiep theo|liet ke|nhung ai|em nao|nhom nay|mon no|mon truot|bang diem|con thieu')):return None
    # Explicit outside scope, stale scope and unknown ID are fail-closed.
    def result(a,topic,people=(),tools=('class_roster',),evidence=()):
        from quality_routes import response
        person=sid(people[0]) if len(people)==1 else None
        r=response(a,'class_roster_'+topic,tools,list(evidence),'STUDENT_STATUS' if person else 'CLASS_STATS',person)
        r['metadata'].update(source_label='Hồ sơ lớp '+str(cls),inference_source='deterministic_class_roster',class_scope=str(cls),class_roster_count=len(rows),advisor_experience=True)
        ctx={'kind':'class_roster_scope','scope':sig,'topic':topic}
        if person:ctx['mssv']=person
        return r,ctx
    def reject(a):
        r,ctx=result(a,'clarification',tools=());return r,{}
    if has(n,r'lop k(?:6[0-8]|7[0-9])|lop khac|toan truong|lop ngoai|sinh vien k(?:6[0-8]|7[0-9])') or (re.search(r'\blop k69 cntt (?:[2-9]|[1-9][0-9])\b',n) and not has(n,re.escape(norm(cls)))):return reject('Dạ cô, em chỉ có hồ sơ của lớp '+str(cls)+'. Cô chọn đúng lớp trước khi tra cứu nhé.')
    if old and follow and not selected and not scope and not old_ok:return reject('Dạ cô, hồ sơ lớp đã thay đổi. Cô xác định lại sinh viên hoặc nhóm cần tra cứu giúp em.')
    if explicit and ids and str(explicit) not in ids:return reject('Dạ cô, sinh viên đang chọn và sinh viên được hỏi không khớp. Cô xác nhận lại đối tượng nhé.')
    if ids and any(x not in byid for x in ids):return reject('Dạ cô, em không tìm thấy mã sinh viên được hỏi trong lớp '+str(cls)+'. Cô kiểm tra lại mã nhé.')
    if selected and not (key or cat or courses or bare_named or has(n,r'ho so|bang diem|mon no|mon truot|mon rot|mon chua dat|mon khong dat|mon da qua|mon da dat|diem tung mon|diem cac mon|ket qua tung mon|lich su hoc|con thieu|con bao nhieu tin chi|con may tin chi|thong tin|la ai|so sanh') or (has(n,ANALYSIS_WORDS) and has(n,r'tinh hinh hoc tap|ket qua hoc tap')) or re.fullmatch(r'\d{8}',n)):return None
    if selected and len(ids)>2:return None  # bulk/complex request remains in existing safety routes
    people=[byid[x] for x in ids]
    if not people and follow and old_ok and old.get('mssv') in byid and not scope and not has(n,r'em nao|sinh vien nao|nhung ai|ca lop|toan lop'):people=[byid[old['mssv']]]
    if has(n,REF) and not people and not scope:return reject('Dạ cô, cô đang nhắc đến sinh viên nào? Cho em tên hoặc MSSV nhé.')
    if not people and not scope and not follow and not (has(n,PERSON) and (cat or key)):return None
    hk=semester(q); current=str(roster.get('current_hoc_ky') or '')
    extra=table_analysis(q,n,scope,people,rows,roster,hk,current,cat,courses,result,reject)
    if extra is not None:return extra
    if not cat and not key and follow and old_ok and old.get('topic') in ('warning','scholarship','overload') and has(n,r'tai sao|vi sao|ly do|chi tiet|tiep theo|liet ke|nhung ai|em nao|bao nhieu'):cat=old['topic']
    # News: read cache only, avoid external generation and do not assume eligibility/deadlines.
    if not people and (has(n,r'tin tuc|thong bao moi|moi nhat|vua cao|tin moi|trang chu uet') or (follow and old_ok and old.get('topic')=='news' and cat=='scholarship')):
        try:payload=news_loader() if callable(news_loader) else {}
        except (OSError,ValueError,TypeError):payload={}
        payload=payload if isinstance(payload,dict) else {}; articles=[]
        for item in payload.get('articles') or []:
            if not isinstance(item,dict):continue
            url=str(item.get('url') or '');p=urlparse(url);host=p.hostname or ''
            if p.scheme not in ('http','https') or not (host=='uet.edu.vn' or host.endswith('.uet.edu.vn') or host=='uet.vnu.edu.vn' or host.endswith('.uet.vnu.edu.vn')):continue
            title=str(item.get('title') or '').strip(); summary=str(item.get('summary') or '')
            t=norm(title+' '+summary)
            if has(n,r'khuyen khich|kkht') and not has(t,r'khuyen khich hoc tap|kkht'):continue
            if not has(t,r'hoc bong|tuyen sinh|dang ky|hoc tap|nghien cuu khoa hoc|sinh vien|viec lam|thuc tap|han nop|thong bao'):continue
            if cat=='scholarship' and not has(t,r'hoc bong|kkht'):continue
            if title:articles.append((title, str(item.get('date') or 'chưa rõ ngày'),url))
        stamp=payload.get('fetched_at') or 'chưa ghi nhận thời điểm'
        a=f'Dạ cô, em kiểm tra tin đã lưu của UET (lần cập nhật: {stamp}).\n\n'
        a+= '\n'.join(f'- {t} — {d}. {u}' for t,d,u in articles[:10]) if articles else 'Chưa thấy thông báo phù hợp trong bản tin đã lưu.'
        if cat=='scholarship':
            a+=f"\n\nHồ sơ lớp có {sum((s.get('assessment') or {}).get('scholarship_priority') is True for s in rows)} sinh viên thuộc nhóm ưu tiên sàng lọc KKHT."
        a+='\n\nCô nên mở thông báo gốc để kiểm tra đối tượng, hạn nộp và hồ sơ trước khi nhắc sinh viên; em chưa xác nhận còn hạn hay đủ điều kiện.'
        return result(a,'news',evidence=[{'source_url':u} for _,_,u in articles[:10]])
    if cat:
        explicit_years=set(re.findall(r'\b20\d{2}\b',q)); roster_years=set(re.findall(r'\b20\d{2}\b',str(roster.get('semester',''))+' '+current))
        if explicit_years and not explicit_years.issubset(roster_years):return reject('Dạ cô, hồ sơ và kết quả sàng lọc chỉ phản ánh kỳ đang lưu; chưa có dữ liệu để xét theo năm được hỏi.')
        if cat=='overload' and not has(n,r'24') and not (old_ok and old.get('topic')=='overload'):return None
        if hk and hk!=current:return reject(f'Dạ cô, kết quả sàng lọc hiện chỉ có ở kỳ {current or roster.get("semester","đang lưu")}; chưa xác nhận được tình trạng kỳ {hk}.')
        group=people or rows
        attr={'warning':'warning_risk','scholarship':'scholarship_priority','overload':'overload_eligible'}[cat]
        passed=[s for s in group if (s.get('assessment') or {}).get(attr) is True]
        unknown=[s for s in group if type((s.get('assessment') or {}).get(attr)) is not bool]
        def line(s):
            ev=s.get('assessment') or {}; v=ev.get(attr)
            a=f'- {identity(s)}: GPA {fmt(field(s,"gpa_semester"))}; ĐRL {fmt(field(s,"drl"))}; nợ {fmt(field(s,"owed_credits"))} TC'
            if cat=='warning' and ev.get('warning_reasons'):a+='; '+ '; '.join(map(str,ev['warning_reasons']))
            if cat=='scholarship' and ev.get('scholarship_tier'):a+='; mức sàng lọc '+str(ev['scholarship_tier'])
            if people:a+='; '+('có tín hiệu' if v is True else 'không thuộc nhóm sàng lọc' if v is False else 'chưa đủ dữ liệu')
            return a+'.'
        label={'warning':'nguy cơ cảnh báo học vụ','scholarship':'ưu tiên xét học bổng KKHT','overload':'xem xét học vượt 24 tín chỉ'}[cat]
        a=f'Dạ cô, trong {len(group)} hồ sơ được hỏi có **{len(passed)} sinh viên** thuộc nhóm {label}.\n\n'
        a+='\n'.join(map(line,people or passed)) or 'Không có trường hợp được đánh dấu trong nhóm này.'
        if cat=='scholarship':
            trapped=[s for s in group if (s.get('assessment') or {}).get('scholarship_trap_low_drl') is True]
            a+=f'\n\n**{len(trapped)} trường hợp vướng điểm rèn luyện:**\n'+ ('\n'.join('- '+identity(s)+': '+str((s.get('assessment') or {}).get('scholarship_trap_reason') or 'cần đối chiếu ĐRL') for s in trapped) or 'Không có.')
        if unknown:a+=f'\n\n{len(unknown)} hồ sơ thiếu kết quả sàng lọc.'
        a+='\n\nĐây là kết quả sàng lọc theo dữ liệu lớp, không phải quyết định chính thức.'
        if cat=='warning':
            if passed:
                a+='\n\n**Ưu tiên hỗ trợ theo từng hồ sơ:**'
                for st in passed:
                    actions=[]; g=field(st,'gpa_semester'); debt=field(st,'owed_credits'); drl=field(st,'drl')
                    if g is not None and g<2:actions.append('rà kết quả học tập và thống nhất tải học phù hợp')
                    if debt is not None and debt>0:actions.append('đối chiếu học phần chưa đạt, ưu tiên học lại theo tiên quyết')
                    if drl is not None and drl<70:actions.append('trao đổi về điểm rèn luyện và hoạt động hỗ trợ')
                    a+='\n- '+identity(st)+': '+('; '.join(actions) if actions else 'xác minh nguyên nhân được đánh dấu trong hồ sơ')+'.'
            a+=' Cô nên đối chiếu bảng điểm và tình trạng học vụ đúng kỳ, gặp riêng từng sinh viên để xác định nguyên nhân, thống nhất kế hoạch hỗ trợ và chuyển trường hợp cần xử lý tới Phòng Đào tạo theo quy định được xác nhận.'
        elif cat=='scholarship':a+=' Cần kiểm tra GPA học kỳ chính thức, ĐRL, điều kiện loại trừ, chỉ tiêu và thông báo học bổng đúng kỳ trước khi kết luận.'
        else:a+=' Cần đối chiếu GPA học kỳ chính thức, kế hoạch học tập, điều kiện tiên quyết và giới hạn đăng ký đúng kỳ trước khi phê duyệt.'
        evidence=[]
        if root is not None:
            try:
                if cat in ('warning','overload'):
                    from regulation import lookup_regulation
                    policy=lookup_regulation(root, 'Cảnh báo học vụ theo Quyết định 3626' if cat=='warning' else 'Giới hạn tín chỉ đăng ký học kỳ chính theo Quyết định 3626')
                    if policy and policy.get('path') and policy.get('sha256') and policy.get('answer'):
                        evidence=[{'source_path':policy['path'],'sha256':policy['sha256'],'source_url':policy.get('source_url')}]
                        a+='\n\n**Căn cứ đối chiếu:** '+ ('Điều 44 QĐ 3626/QĐ-ĐHQGHN.' if cat=='warning' else 'Quy định về khối lượng đăng ký học tập trong QĐ 3626/QĐ-ĐHQGHN.')
                        a+='\n'+str(policy['answer'])+'\nCác chỉ số tổng hợp trong hồ sơ chưa đủ để xác nhận toàn bộ điều kiện pháp lý, cần đối chiếu kỳ và khóa.'
                elif cat=='scholarship' and current=='2025.1':
                    from advisor_uet_fast import old_scholarship
                    ref=old_scholarship(root,'QĐ 4618 năm 2024 học bổng KKHT xét GPA hay CPA?', 'qd 4618 nam 2024 hoc bong kkht xet gpa hay cpa')
                    if ref:
                        rr,_=ref; md=rr.get('metadata') or {}; evidence=md.get('advisor_sources') or md.get('sources') or []
                        if evidence:a+='\n\n**Căn cứ tham khảo đúng giai đoạn:** '+rr['answer']+'\nCần xác minh thông báo áp dụng cho kỳ hồ sơ trước khi xét chính thức.'
            except (OSError,ValueError,TypeError,KeyError,ImportError,AttributeError):pass
        if not evidence:a+='\n\nChưa xác minh được căn cứ quy chế đủ để quyết định chính thức cho kỳ đang xét.'
        return result(a,cat,people,tools=('class_roster','class_screening'),evidence=evidence)
    # Unrelated policy, hypothetical arithmetic, broad procedures retain baseline routing.
    if has(n,r'bao luu|rut hoc phan|rut bot hoc phan|hoc phi|quy che|quy dinh|chuan dau ra|tot nghiep|tuyen sinh|hoc bong') and not (key or courses):return None
    cmap={c.get('ma_mon'):c for c in roster.get('courses') or [] if isinstance(c,dict)}
    if len(courses)>1:return None
    if courses:
        c=courses[0];code=c.get('ma_mon');group=people or rows
        grade=[(s,g) for s in group for g in s.get('bang_diem') or [] if g.get('ma_mon')==code and (not hk or g.get('hoc_ky')==hk)]
        if not grade:return result(f'Dạ cô, chưa có bản ghi điểm {code} trong phạm vi vừa hỏi.','course',people)
        if people:
            return result('Dạ cô, kết quả học phần trong hồ sơ:\n\n'+'\n'.join(f'- {identity(s)}: {row_text(g,c)}' for s,g in grade),'course',people)
        fail=[(s,g) for s,g in grade if g.get('dat') is False]; scores=[number(g.get('diem_10')) for _,g in grade]; scores=[v for v in scores if v is not None]
        a=f'Dạ cô, học phần {code} – {c.get("ten_mon")}: {len({sid(s) for s,_ in grade})} sinh viên, {len(grade)} bản ghi điểm, {len(fail)} lượt không đạt.'
        if scores:a+=f' Điểm hệ 10 trung bình các bản ghi: {fmt(round(statistics.mean(scores),2))}; thấp nhất {fmt(min(scores))}; cao nhất {fmt(max(scores))}.'
        if has(n,r'cao nhat|thap nhat|diem cao|diem thap') and scores:
            v=min(scores) if has(n,r'thap nhat|diem thap') else max(scores);a+='\n\n'+'\n'.join('- '+identity(s)+': '+row_text(g,c) for s,g in grade if number(g.get('diem_10'))==v)
        elif has(n,r'truot|rot|khong dat|chua dat'):a+='\n\n'+ ('\n'.join('- '+identity(s)+': '+row_text(g,c) for s,g in fail) or 'Không có lượt không đạt.')
        elif has(n,r'danh sach|liet ke|diem tung|bang diem'):a+='\n\n'+'\n'.join('- '+identity(s)+': '+row_text(g,c) for s,g in grade)
        return result(a,'course',tools=('class_roster','course_statistics'))
    if people:
        if hk and hk!=current and key in ('gpa_semester','cpa','accumulated_credits','owed_credits'):
            return reject('Dạ cô, hồ sơ không có chỉ số tổng hợp độc lập cho kỳ '+hk+'. Cô có thể hỏi điểm từng môn hoặc ĐRL kỳ đó.')
        if has(n,r'mon no|mon truot|mon rot|mon chua dat|mon khong dat|mon da dat|mon da qua|bang diem|diem tung mon|diem cac mon|ket qua tung mon|lich su hoc'):
            a=[];failed=has(n,r'mon no|mon truot|mon rot|mon chua dat|mon khong dat');passed=has(n,r'mon da dat|mon da qua')
            for s in people:
                grades=[g for g in s.get('bang_diem') or [] if (not hk or g.get('hoc_ky')==hk) and (not failed or g.get('dat') is False) and (not passed or g.get('dat') is True)]
                a.append(f'**{identity(s)} — {len(grades)} bản ghi phù hợp**\n'+ ('\n'.join('- '+row_text(g,cmap.get(g.get('ma_mon'),{})) for g in grades) or 'Không có bản ghi phù hợp.'))
            return result('Dạ cô, đây là kết quả từ bảng điểm:\n\n'+'\n\n'.join(a),'grades',people)
        if key=='drl' and (hk or has(n,r'cac ky|tung ky|qua cac ky|lich su')):
            a=[]
            for s in people:
                d=[x for x in s.get('drl_theo_ky') or [] if not hk or x.get('hoc_ky')==hk]
                a.append(identity(s)+': '+('; '.join(f"kỳ {x.get('hoc_ky')}: {fmt(number(x.get('diem_drl')))}" for x in d) or 'chưa có bản ghi phù hợp'))
            return result('Dạ cô, điểm rèn luyện theo kỳ:\n\n'+'\n'.join('- '+x for x in a),'student',people)
        chosen=fields or list(LABEL)
        if has(n,r'con thieu|con bao nhieu tin chi|con may tin chi') and not has(n,r'no|truot|chua dat'):
            total=number(roster.get('total_program_credits'));a=[]
            for s in people:
                earned=field(s,'accumulated_credits');a.append(f'- {identity(s)}: '+(f'{fmt(total)} − {fmt(earned)} = {fmt(max(0,total-earned))} tín chỉ, nếu các tín chỉ đã tích lũy thuộc CTĐT.' if total is not None and earned is not None else 'chưa đủ số liệu.'))
            return result('Dạ cô, số tín chỉ còn thiếu theo tổng khối lượng:\n'+'\n'.join(a)+'\nCần kiểm tra học phần bắt buộc, tự chọn và các điều kiện tốt nghiệp riêng.','student',people)
        a='Dạ cô, thông tin từ hồ sơ lớp '+str(cls)+':\n\n'+'\n'.join('- **'+identity(s)+'**: '+'; '.join(LABEL[k]+': '+fmt(field(s,k)) for k in chosen)+'.' for s in people)
        if any(k in chosen for k in ('gpa_semester','cpa')):a+='\n\n'+gpa_note()
        return result(a,'student',people)
    # Explicit class aggregates only; never substitute unrelated cohort/program totals.
    if not scope and not follow and not has(n,PERSON):return None
    if has(n,r'mon nao|hoc phan nao') and has(n,r'truot|rot|khong dat|chua dat'):
        counts={code:len({sid(s) for s in rows if any(g.get('ma_mon')==code and g.get('dat') is False for g in s.get('bang_diem') or [])}) for code in cmap}
        if counts:
            mx=max(counts.values()); a='Dạ cô, học phần có nhiều sinh viên từng không đạt nhất:\n'+'\n'.join(f'- {code} – {cmap[code].get("ten_mon")}: {v} sinh viên.' for code,v in counts.items() if v==mx)
            return result(a,'course_statistics')
    if key:
        if hk and hk!=current:return reject('Dạ cô, chưa có chỉ số tổng hợp của cả lớp cho kỳ '+hk+'.')
        vals=[(s,field(s,key)) for s in rows if field(s,key) is not None]
        if not vals:return result('Dạ cô, hồ sơ chưa có chỉ số này.','class_metric')
        values=[v for _,v in vals]; a=f'Dạ cô, {LABEL[key]} của lớp {cls} (có {len(vals)}/{len(rows)} hồ sơ): '
        threshold=re.search(r'(?i)(?:dưới|duoi|trên|tren|từ|tu|ít nhất|it nhat|cao hơn|cao hon|thấp hơn|thap hon|không quá|khong qua)\s*(\d+(?:[.,]\d+)?)',q)
        if threshold:
            cutoff=float(threshold[1].replace(',','.')); op=norm(threshold[0]).split()[0]; phrase=norm(threshold[0]);pred=(lambda v:v<=cutoff) if phrase.startswith('khong qua') else (lambda v:v>=cutoff) if phrase.startswith(('tu ','it nhat')) else (lambda v:v<cutoff) if phrase.startswith(('duoi','thap hon')) else (lambda v:v>cutoff)
            matched=[(s,v) for s,v in vals if pred(v)];a+=f'{len(matched)} sinh viên thỏa ngưỡng được hỏi.\n\n'+'\n'.join(f'- {identity(s)}: {fmt(v)}' for s,v in matched)
        elif has(n,r'cao nhat|thap nhat|top|xep hang|nhieu nhat|it nhat'):
            low=has(n,r'thap nhat|it nhat');m=re.search(r'\btop (\d{1,2})\b',n);rank=sorted(vals,key=lambda x:x[1],reverse=not low);lim=max(1,min(len(rank),int(m[1]) if m else 1));cut=rank[lim-1][1];matched=[(s,v) for s,v in rank if v<=cut] if low else [(s,v) for s,v in rank if v>=cut];a+='\n\n'+'\n'.join(f'- {identity(s)}: {fmt(v)}' for s,v in matched)
        elif has(n,r'danh sach|liet ke|tung em|tung sinh vien'):a+='\n\n'+'\n'.join(f'- {identity(s)}: {fmt(v)}' for s,v in vals)
        else:a+=f'trung bình {fmt(round(statistics.mean(values),2))}, thấp nhất {fmt(min(values))}, cao nhất {fmt(max(values))}.'
        if key in ('gpa_semester','cpa'):a+='\n\n'+gpa_note()
        return result(a,'class_metric')
    if has(n,r'si so|bao nhieu sinh vien|bao nhieu em|tong so sinh vien|danh sach sinh vien|danh sach lop|bang sinh vien|bang du lieu sinh vien|bang ho so sinh vien|lop co bao nhieu|tong quan|tinh hinh lop|thong ke lop|ho so lop'):
        a=f'Dạ cô, lớp {cls} có **{len(rows)} sinh viên**. Kỳ hồ sơ: {roster.get("semester") or current or "chưa rõ"}.'
        if has(n,r'danh sach'):a+='\n\n'+'\n'.join('- '+identity(s) for s in rows)
        else:a+='\n\n'+ '; '.join(f'{sum((s.get("assessment") or {}).get(k) is True for s in rows)} {label}' for k,label in [('warning_risk','nguy cơ cảnh báo'),('scholarship_priority','ưu tiên xét KKHT'),('overload_eligible','xem xét học vượt')])+'.'
        return result(a,'summary')
    return None


def draft_handoff(question, prior, explicit, roster):
    """Bridge only a signed, unambiguous private invitation to the existing tool.
    The caller has already checked AUTO/advisor mode and the RED gate.
    Never transfer identity to a public invitation, another person, or a stale scope.
    """
    n=norm(question); p=prior or {}; rows=roster.get('students') or []
    if (explicit or p.get('kind')!='class_roster_scope' or not p.get('mssv')
        or p.get('scope')!=signature(roster) or not has(n,REF)
        or has(n,BLOCK) or has(n,r'ca lop|toan lop|thong bao chung|cong khai|nhom lop|lop khac|sinh vien khac|em khac|ban khac|gui ngay|gui email|gui di')
        or re.search(r'(?<!\d)\d{8}(?!\d)',question)
        or not has(n,r'soan|viet|tao|chuan bi')
        or not has(n,r'email|tin nhan|loi nhan|thu moi')
        or not has(n,r'moi|hen|trao doi|tu van')):return None
    sid0=str(p['mssv'])
    if sum(sid(st)==sid0 for st in rows)!=1:return None
    # Even a named recipient must not override an inherited referent implicitly.
    if any(norm(name(st)) and has(n,re.escape(norm(name(st)))) for st in rows):return None
    from quality import norm as legacy_norm
    from quality_workflows import snapshot
    from advisor_draft import route as draft
    legacy={'kind':'student','mssv':sid0,'scope':snapshot(roster)}
    # Existing draft route resolves explicit/classified recipients, not student tokens.
    # Supply only the verified recipient to this read-only tool; keep original question.
    return draft(question,legacy_norm(question),legacy,sid0,None,roster)
