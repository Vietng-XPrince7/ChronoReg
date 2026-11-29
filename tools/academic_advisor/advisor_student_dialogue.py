"""Public self-declared study scope and basic academic tasks; no roster inference."""
import re
from quality import norm
from quality_routes import response,source_response
from advisor_source_precision import PROGRAMS,programs
from advisor_quality_gate import get,scoped
from reference_knowledge import cohort_request

LABELS={'cntt':'Công nghệ thông tin','httt':'Hệ thống thông tin','khmt':'Khoa học máy tính','ktmt':'Kỹ thuật máy tính','ktvt':'Kỹ thuật điện tử - viễn thông','ktrb':'Kỹ thuật Robot'}
LABELS.update({'mmtttdl':'Mạng máy tính và truyền thông dữ liệu','agricultural-technology':'Công nghệ nông nghiệp','artificial-intelligence':'Trí tuệ nhân tạo','biotechnology':'Công nghệ sinh học','civil-engineering':'Công nghệ kỹ thuật xây dựng','control-and-automation':'Kỹ thuật điều khiển và tự động hóa','data-science':'Khoa học dữ liệu','energy-engineering':'Kỹ thuật năng lượng','engineering-mechanics':'Cơ kỹ thuật','engineering-physics':'Vật lý kỹ thuật','industrial-graphic-design':'Thiết kế công nghiệp và đồ họa','materials-engineering':'Kỹ thuật vật liệu','mechatronics-engineering':'Kỹ thuật cơ điện tử','space-engineering':'Kỹ thuật không gian'})
def label(p):return LABELS.get(p,PROGRAMS[p][0].capitalize())
def has(n,p):return bool(re.search(r'\b(?:'+p+r')\b',n))
def reply(a,tag,ctx=None):return response(a,tag,['academic_dialogue'],category='GENERAL_KNOWLEDGE'),ctx or {}
def scope_ctx(p,y,comparison=None):
    d={'kind':'public_study_scope','program':p,'cohort':y}
    if comparison is not None:d['previous_cohort']=comparison
    return d

def valid_scope(prior):
    return prior.get('kind')=='public_study_scope' and prior.get('program') in PROGRAMS and type(prior.get('cohort')) is int and 2019<=prior['cohort']<=2026

# A pending total-credit lookup carries only typed public slots, not a roster,
# free-form previous question, or an inferred student profile.
def pending_total(p=None,y=None):
    return {'kind':'public_credit_clarification','program':p,'cohort':y}

def ask_total_scope(p,y):
    if p and not y:
        text=f'Bạn muốn xem tổng tín chỉ ngành {label(p)} của khóa tuyển sinh nào?'
    elif y and not p:
        text=f'Bạn muốn xem chương trình đào tạo ngành nào của khóa QH-{y}?'
    else:
        text='Bạn muốn xem chương trình đào tạo ngành nào và khóa tuyển sinh nào?'
    return reply(text,'academic_scope_question',pending_total(p,y))

def short_cohort_switch(n):
    contrast=r'(?:(?:the|vay) (?:con )?|con |neu |doi sang |chuyen sang |y minh la (?:khoa cu ay )?)(?:ben )?'
    slot=r'(?:khoa |qh )*(?:k(?:6[7-9]|7[01])|20\d{2})'
    return bool(re.fullmatch(contrast+slot+r'(?: (?:thi sao|the nao|sao|nhe|nha|a))?',n))

def continue_total_scope(root,q,prior):
    if prior.get('kind')!='public_credit_clarification' and not (valid_scope(prior) and prior.get('focus')=='total'):return None
    from advisor_knowledge_use import PRIVATE,UNSAFE
    n=norm(q)
    if valid_scope(prior) and re.match(r'^(?:minh|em|toi) (?:dang )?(?:hoc|la sinh vien)\b',n):return None
    if not 1<=len(q)<=120 or PRIVATE.search(n) or UNSAFE.search(n) or re.search(r'https?://|\S+@\S+|[<>]',q):return None
    # Accept only a whole-turn slot reply; unrelated questions must go through
    # normal routing. Recognize program aliases in either order with cohort.
    named=programs(q)
    if len(named)>1:return None
    p=next(iter(named),None)
    years=set(int(v)+1955 for v in re.findall(r'\bk(6[7-9]|7[01])\b',n))|set(int(v) for v in re.findall(r'\b20\d{2}\b',n))
    if len(years)>1:return None
    y=next(iter(years),None)
    if y is not None and not 2019<=y<=2026:return None
    if not p and not y:return None
    tail=n
    if p:
        for alias in sorted(PROGRAMS[p],key=len,reverse=True):
            tail=re.sub(r'\b'+re.escape(alias)+r'\b',' ',tail)
    tail=re.sub(r'\b(?:k6[7-9]|k7[01]|20\d{2})\b',' ',tail)
    tail=re.sub(r'\b(?:nganh|khoa|qh|uet|minh|em|toi|hoc|dang|la|a|nhe|nha)\b',' ',tail)
    # A completed total lookup may be followed by a short contrastive slot
    # update, e.g. 'thế còn K70 (thì sao)?'. Match the whole remaining turn,
    # not just a cue anywhere in the question. Never consume another task.
    if tail.strip():
        short_switch=valid_scope(prior) and prior.get('focus')=='total' and y is not None and not p and short_cohort_switch(n)
        if not short_switch:return None
    oldp=prior.get('program');oldy=prior.get('cohort')
    if oldp not in PROGRAMS:oldp=None
    if type(oldy) is not int or not 2019<=oldy<=2026:oldy=None
    # A different explicitly named program does not inherit an old cohort.
    cy=y if y is not None else (oldy if not p or p==oldp or not oldp else None)
    p=p or oldp
    if not p or not cy:return ask_total_scope(p,cy)
    found=route(root,f'Ngành {label(p)} QH-{cy} tổng số tín chỉ là bao nhiêu?',{})
    if found:
        result,ctx=found
        if valid_scope(prior) and valid_scope(ctx):
            for key in ('home_program','home_cohort'):
                if key in prior:ctx.setdefault(key,prior[key])
            if p==oldp and cy!=oldy and oldy is not None:ctx['previous_cohort']=oldy
        return result,ctx
    return reply(f'Mình chưa đọc được tổng tín chỉ ngành {label(p)} khóa QH-{cy}.','academic_scope_unavailable')

def curriculum(root,p,y):
    from advisor_curriculum_overview import route as lookup
    return lookup(root,f'Nội dung chương trình đào tạo ngành {PROGRAMS[p][0]} QH-{y}',{})

def verified_clause(root,a,k):
    try:return get(root,a,k)
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return None

def route(root,q,prior):
    from advisor_knowledge_use import PRIVATE,UNSAFE
    n=norm(q)
    # Expand unambiguous academic shorthand only inside this public scope route.
    n=re.sub(r"\btc\b","tin chi",n);n=re.sub(r"\bkltn\b","khoa luan tot nghiep",n);n=re.sub(r"\b(?:ko|khg)\b","khong",n)
    if not 2<=len(q)<=700 or PRIVATE.search(re.sub(r"\bdanh sach (?:mon|hoc phan)\b", "cac mon", n)) or UNSAFE.search(re.sub(r'\bthuoc (?:dinh huong|huong)\b','trong huong',re.sub(r'\bbat dau tu dau\b','bat dau',n))) or re.search(r'https?://|\S+@\S+|[<>]',q):return None
    if prior.get('kind') in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent'):return None
    if not prior and short_cohort_switch(n):
        return reply('Bạn muốn tra cứu nội dung nào của khóa này? Bạn cho mình biết ngành và nội dung cần xem nhé.', 'academic_scope_question')
    if has(n,'hutech|ulis|uit|bach khoa|truong khac|thac si|tien si|thong tu|nghi dinh|quy che moi|quy che cu') or any(x!='3626' for x in re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n)):return None
    if re.fullmatch(r'(?:xin chao|chao (?:ban|em|co)|hello|hi)(?: (?:ban |em )?co the giup (?:minh|em|toi) (?:nhung )?gi)?|(?:ban|em) (?:co the )?(?:giup|ho tro) (?:minh|em|toi) (?:nhung )?gi',n):
        return reply('Chào bạn! Mình là trợ lý học tập UET. Bạn có thể hỏi về quy chế, học phí, học bổng, tuyển sinh, chương trình đào tạo, GPA/CPA hoặc nhờ mình tư vấn chọn môn và lập kế hoạch học tập. Bạn cần hỗ trợ gì?', 'academic_greeting',prior if valid_scope(prior) else None)
    if re.fullmatch(r'(?:em |minh |toi )?(?:cam on|thank you|thanks)(?: (?:ban|em|co))?(?: nhe| nha| nhieu)?',n):return reply('Không có gì! Chúc bạn học tốt nhé.', 'academic_thanks',prior if valid_scope(prior) else None)
    if re.fullmatch(r'uet (?:la truong gi|la gi|viet tat cua gi|la viet tat cua gi)|(?:truong )?uet ten day du la gi',n):return reply('UET là University of Engineering and Technology – **Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội (ĐHQGHN)**. Trường đào tạo và nghiên cứu trong các lĩnh vực công nghệ, kỹ thuật và khoa học liên quan.','institution_identity')
    if re.fullmatch(r'k(6[7-9]|7[01]) (?:la )?(?:khoa (?:tuyen sinh |nhap hoc )?|tuyen sinh |nhap hoc )?(?:nam bao nhieu|nam nao|nam may)',n):
        y=cohort_request(q);return reply(f'K{y-1955} là khóa tuyển sinh năm **{y}** (QH-{y}).','cohort_explanation')
    # A greeting may introduce a declaration in the same turn. Strip only a
    # recognized salutation immediately before a first-person study declaration;
    # the full remaining program/cohort must still match exactly.
    declaration=re.sub(r'^(?:xin chao(?: ban)?|chao (?:ban|em|co)|hello|hi) (?=(?:em|minh|toi) )','',n,count=1)
    intro=r'^(?:em|minh|toi) (?:(?:dang )?hoc (?:nganh )?|la sinh vien (?:nganh )?)'
    if re.match(intro,declaration):
        tail=re.sub(intro,'',declaration,count=1)
        m=re.fullmatch(r'(.+?) (?:k(6[7-9]|7[01])|(?:khoa|qh) (20\d{2}))(?: uet)?',tail)
        if m:
            found=[p for p,aliases in PROGRAMS.items() if m[1] in aliases];y=cohort_request(q)
            if len(found)==1 and y in range(2022,2027):
                p=found[0];return reply(f'Bạn học ngành {label(p)}, khóa QH-{y}. Bạn muốn tìm hiểu chương trình đào tạo, chọn học phần hay lập kế hoạch học tập?', 'academic_scope_saved',scope_ctx(p,y))
    # Resolve only narrow, explicitly contextual curriculum requests. If the
    # token is absent/expired or belongs to another topic, ask rather than search
    # unrelated regulations about credit transfer or generic admissions.
    # Resolve intent and scope independently: a credit question can be phrased
    # as a noun phrase, a request, or an anaphoric follow-up.
    named=programs(q); explicit=cohort_request(q)
    intake=re.findall(r"\btuyen sinh (?:nam )?(20\d{2})\b",n)
    if len(intake)==1 and len(named)==1 and has(n,"tin chi|chuong trinh|ctdt") and not has(n,"diem chuan|chi tieu|xet tuyen|phuong thuc|ho so"):
        if explicit and explicit!=int(intake[0]):return reply("Bạn xác nhận lại khóa tuyển sinh muốn tra cứu nhé.","academic_scope_question")
        explicit=int(intake[0]);n=re.sub(r"\btuyen sinh (?:nam )?20\d{2}\b","khoa "+intake[0],n)
    from advisor_course_reference import CODE
    if len(named)>1:
        # Only discard an explicit self-description before a target request.
        # Never resolve an actual comparison, two targets or a negated target.
        parts=re.split(r"\b(?:nhung|con) (?:minh |em |toi )?muon (?:xem|tra cuu|tim hieu|hoi ve)\b",n,maxsplit=1)
        if len(parts)==2 and re.match(r"^(?:minh|em|toi) (?:dang )?(?:hoc|la sinh vien)\b",parts[0]) and not has(n,'so sanh|chenh lech|khac nhau|khong muon|khong phai|hay la|hoc phi|hoc bong|diem chuan|quy che') and len(programs(parts[0]))==1 and len(programs(parts[1]))==1 and cohort_request(parts[1]) and has(parts[1],'tin chi'):
            result=route(root,parts[1].strip(),{})
            if result:return result
        return None
    if CODE.search(q):return None
    blocked=has(n,'hoc phi|hoc bong|tuyen sinh|diem chuan|chuyen doi|cong nhan|hoc lai|cai thien|cpa|gpa|con no|con thieu|mien|quy che|dieu kien|thac si|tien si|nam hoc|clc|chat luong cao|nhat ban|chuan dau ra|plo|cdr|muc tieu dao tao|vi tri viec lam|co hoi viec lam')
    # Personal progress is distinct from program-wide credit totals.
    blocked=blocked or has(n,'da tich luy|tich luy duoc|con bao nhieu|tin chi con lai')
    totals=not blocked and has(n,'tin chi') and has(n,'bao nhieu|may|tong so|tong tin chi|tong cong|chenh nhau') and (has(n,'chuong trinh|ctdt|nganh|tong so tin chi|tong tin chi') or bool(named)) and not has(n,'hoc phan|mon hoc|khoa luan|thuc tap|do an|khoi kien thuc|nhom kien thuc')
    if not blocked and valid_scope(prior) and prior.get('focus')=='total' and has(n,'tong la bao nhieu|tong bao nhieu|tong cong bao nhieu') and (named or has(n,'nganh do|nganh minh')):totals=True
    overview=not blocked and (has(n,'khoi kien thuc|nhom kien thuc|cau truc|khung chuong trinh') or (has(n,'nganh minh|nganh cua minh|nganh cua em|nganh em') and has(n,'danh sach mon|danh sach hoc phan')) or (has(n,'chuong trinh|ctdt|nganh') and has(n,'gom nhung gi|hoc nhung mon nao|co nhung mon nao|co nhung hoc phan nao|gom nhung hoc phan nao|mon tieu bieu')))
    follow=re.fullmatch(r'(?:the|vay|con) (?:khoa|qh) (20\d{2})(?: (?:thi sao|the nao|thi (?:tong (?:so )?tin chi|so tin chi|chuong trinh) (?:la |co |can )?(?:bao nhieu|may)(?: tin chi)?))?',n)
    years_explicit=set(map(int,re.findall(r'\b20\d{2}\b',n)))|{1955+int(k) for k in re.findall(r'\bk(6[7-9]|7[01])\b',n)}
    compare=not blocked and has(n,'so sanh|khac nhau|co gi khac|thay doi|chenh nhau|chenh lech') and (has(n,'hai khoa|2 khoa') or (len(named)==1 and len(years_explicit)==2 and (totals or overview)))
    thesis=not blocked and has(n,'khoa luan|do an tot nghiep|thuc tap') and has(n,'bao nhieu tin chi|may tin chi|so tin chi|phuong an thay the|khong lam khoa luan|thay the khoa luan|thay the')
    direction=not blocked and has(n,'mon|hoc phan') and has(n,'thuoc huong|thuoc dinh huong|trong huong|trong dinh huong|theo huong|theo dinh huong')
    career=not blocked and has(n,'nen hoc|nen chon|chon mon|hoc cac mon') and has(n,'ky su du lieu|data engineer|theo huong du lieu lon|theo ai|theo tri tue nhan tao|lam ai|he thong nhung|firmware|vi dieu khien')
    if any((totals,overview,follow,compare,thesis,direction,career)):
        if len(years_explicit)>1 and not compare:return reply("Bạn muốn tra cứu khóa tuyển sinh nào? Mình không tự chọn giữa các khóa được nêu.","academic_scope_question")
        scoped_prior=valid_scope(prior)
        p=next(iter(named),None) or (prior['program'] if scoped_prior else None)
        y=explicit or (prior['cohort'] if scoped_prior and (prior['program']==p or has(n,'cung khoa|khoa do|giu nguyen khoa|van khoa ay|van khoa do|cung khoa ay|khoa nhu cu|giu khoa')) else None)
        if follow:y=int(follow[1])
        if p and not y and overview and not (totals or follow or compare or thesis or direction or career):return None
        if not p or not y:
            if totals and not compare:return ask_total_scope(p,y if y and 2019<=y<=2026 else None)
            return reply('Bạn muốn xem chương trình đào tạo ngành nào và khóa tuyển sinh nào?', 'academic_scope_question',prior if scoped_prior else None)
        if not 2019<=y<=2026:return reply('Mình chưa có chương trình đào tạo cho khóa này.','academic_scope_unavailable',prior if scoped_prior else None)
        old=prior.get('previous_cohort') if scoped_prior and prior['program']==p else None
        if scoped_prior and prior['program']==p and prior['cohort']!=y:old=prior['cohort']
        ctx=scope_ctx(p,y,old);focus='total' if totals or (follow and prior.get('focus')=='total') else 'overview';ctx['focus']=focus
        from advisor_curriculum_overview import compare_structure,render
        if compare:
            years=sorted(years_explicit) if named else []
            if len(years)!=2:years=sorted({old,y}) if type(old) is int and old!=y else []
            if len(years)!=2:return reply(f'Bạn muốn so sánh CTĐT ngành {label(p)} khóa {y} với khóa nào?', 'academic_scope_question',ctx)
            result=compare_structure(root,f'So sánh cấu trúc chương trình đào tạo ngành {PROGRAMS[p][0]} khóa {years[0]} và khóa {years[1]}')
            if result:
                r=result[0]
                if totals:
                    nums=[]
                    for yy in years:
                        f=curriculum(root,p,yy)
                        matches=re.findall(r'(?m)^\|\s*Tổng(?: số tín chỉ[^|]*)?\s*\|\s*(\d{2,3})\s*\|',f[0]['answer']) if f else []
                        if len(matches)!=1:break
                        nums.append(int(matches[0]))
                    if len(nums)==2:
                        r['answer']=f'Ngành {label(p)}: QH-{years[0]} có **{nums[0]} tín chỉ**, QH-{years[1]} có **{nums[1]} tín chỉ**; chênh lệch **{abs(nums[1]-nums[0])} tín chỉ** theo tổng ghi trong các bản CTĐT. Không suy ra tương đương học phần.'
                return r,scope_ctx(p,years[1],years[0])
            return reply(f'Mình chưa đọc đủ hai bản CTĐT ngành {label(p)} để so sánh.','academic_scope_unavailable',ctx)
        if thesis or direction or career:
            from advisor_curriculum_focused import focused
            found=focused(root,p,y,n if thesis else q,'thesis' if thesis else 'direction' if direction else 'career')
            if found:return found,ctx
            return reply(f'Mình chưa tìm được học phần phù hợp trong CTĐT ngành {label(p)} QH-{y}.','academic_scope_unavailable',ctx)
        if overview and not totals and has(n,'khoi kien thuc') and has(n,'moi khoi|tung khoi|bao nhieu tin chi|may tin chi') and not has(n,'mon|hoc phan|tieu bieu'):
            found=render(root,f'CTĐT ngành {PROGRAMS[p][0]} QH-{y} có các khối kiến thức nào, mỗi khối bao nhiêu tín chỉ?')
        else:found=curriculum(root,p,y)
        if found:
            r,_=found
            if focus=='total':
                matches=re.findall(r'(?m)^\|\s*(Tổng(?: số tín chỉ[^|]*)?)\s*\|\s*(\d{2,3})\s*\|',r['answer'])
                if len(matches)==1 and not any(x in r['answer'] for x in ('chưa đọc được nguồn','chưa đọc được nội dung','Các bản/nhóm chưa đối chiếu')):
                    title,num=matches[0];note='' if norm(title)=='tong' else '\n\n'+title.strip().strip('*_').replace(' _','').replace('_ ','').replace(' *','').replace('* ','').strip()+'.'
                    if 'Các khối đọc được chưa đối chiếu khớp tổng' in r['answer']:note+='\n\nCác khối trong bảng chưa cộng khớp tổng ghi trong tài liệu.'
                    r['answer']=f'Chương trình đào tạo ngành **{label(p)} QH-{y}** có **{num} tín chỉ**.'+note
                elif len({num for _,num in matches})>1 and not any(x in r['answer'] for x in ('chưa đọc được nguồn','chưa đọc được nội dung','Các bản/nhóm chưa đối chiếu')):
                    # Keep every distinct source value; do not decide precedence by file name.
                    vals=sorted({int(num) for _,num in matches})
                    r['answer']=f'CTĐT ngành **{label(p)} QH-{y}** có các bản lưu ghi tổng khác nhau: '+', '.join(f'**{v} tín chỉ**' for v in vals)+'. Mình chưa xác minh được bản nào thay thế bản nào, nên chưa thể khẳng định một tổng duy nhất. Bạn cần đối chiếu quyết định CTĐT áp dụng cho khóa này.'
            if focus=='overview':r['answer']=f'Ngành {label(p)} QH-{y}:\n\n'+r['answer']
            return r,ctx
        return reply(f'Mình chưa đọc được chương trình ngành {label(p)} khóa QH-{y}.','academic_scope_unavailable',ctx)
    if re.fullmatch(r'(?:giai thich |dinh nghia )?(?:hoc phan|mon(?: hoc)?) tien quyet (?:la gi|nghia la gi|nghia la the nao)',n):
        from regulation import read_articles,clause,TEXT,PDF_SHA,SOURCE_URL,compact
        from advisor_evidence import fresh_ledger,blocked_qd
        try:
            if blocked_qd(fresh_ledger(root)):return None
            articles,sha=read_articles(root);body=compact(clause(articles[5][1],2));m=re.search(r'd\) Học phần tiên quyết[^;]+',body)
            if m and 'phai tich luy truoc khi hoc hoc phan do' in norm(m[0]):
                c=dict(path=TEXT,sha256=sha,source_url=SOURCE_URL,pdf_sha256=PDF_SHA,answer=m[0]+';',articles=[{'article':5,'clause':2}]);r=source_response('**Học phần tiên quyết** là học phần bạn phải tích lũy trước khi học học phần tiếp theo. Ví dụ, nếu môn A là tiên quyết của môn B thì cần hoàn thành đạt môn A trước khi học B.\n\nCăn cứ: điểm d khoản 2 Điều 5 QĐ 3626.','prerequisite_definition',c);r['metadata']['advisor_intent']='prerequisite_definition';return r,{}
        except (OSError,ValueError,KeyError,TypeError,AttributeError):pass
        return reply('Học phần tiên quyết là môn cần hoàn thành trước khi học một môn khác. Bạn muốn kiểm tra môn tiên quyết của học phần nào?', 'academic_definition')
    if has(n,'hoc ky phu|ky he|ky phu') and has(n,'bat buoc|phai hoc|co can hoc') and not has(n,'hoc phi|hoc bong|lich thi|lich hoc|tin chi|rut|mon nao|hoc phan nao'):
        scope=scoped(q)
        if scope:
            c=verified_clause(root,21,1)
            if c and 'doi voi hoc ky phu thu truong don vi dao tao quy dinh' in norm(c['answer']):
                r=source_response(scope+': khoản 1 Điều 21 giao thủ trưởng đơn vị đào tạo quy định việc đăng ký học kỳ phụ. **Không thể coi mọi sinh viên đều bắt buộc học kỳ phụ chỉ vì trường có tổ chức học kỳ này.** Bạn nên xem kế hoạch của ngành và thông báo đăng ký kỳ phụ; nếu không có học phần cần hoàn thành, hãy cân nhắc nghỉ hoặc tự học.','summer_term_guidance',c);r['metadata']['advisor_intent']='summer_term_guidance';return r,{}
        return reply('Việc học kỳ phụ phụ thuộc chương trình và thông báo của trường. Bạn học ngành nào, khóa nào để mình đối chiếu?', 'summer_term_scope')
    if has(n,'chung chi|vstep|ielts|toefl') and has(n,'chuan dau ra|cdr') and has(n,'cap nhat|nop|cong nhan|thu tuc') and not has(n,'mien hoc|mien thi|quy doi|chuyen doi diem|tuyen sinh|moi nhat|online|truc tuyen|so sanh|co du dieu kien'):
        if len(set(re.findall(r'\b20\d{2}\b',n)))>1 or len(set(re.findall(r'\bk\d{2}\b',n)))>1:return None
        y=cohort_request(q) or (prior['cohort'] if valid_scope(prior) else None)
        if y is None:return reply('Bạn thuộc khóa tuyển sinh nào? Với chứng chỉ ngoại ngữ, cần đối chiếu loại chứng chỉ, cơ sở cấp, thời hạn và chuẩn đầu ra của ngành trước khi nộp minh chứng cho Phòng Đào tạo.','language_scope_question')
        if y in range(2022,2026):
            from advisor_release_counsel import language
            try:return language(root,f'UET QH-{y} cập nhật chứng chỉ ngoại ngữ chuẩn đầu ra')
            except (OSError,ValueError,KeyError,TypeError):return None
    if has(n,'hoc phi') and has(n,'hoc lai') and has(n,'hoc lan dau') and has(n,'giong nhau|khac nhau|khac gi|bang nhau') and not has(n,'thac si|tien si') and not re.search(r'\b(?:20\d{2}|k\d{2})\b',n):
        return reply('Không nhất thiết giống nhau. Học phí học lần đầu và học lại có thể có định mức khác nhau tùy khóa, chương trình và năm học. Bạn cho mình biết khóa tuyển sinh, ngành, loại chương trình và năm học cần so sánh nhé.', 'fee_comparison_scope')
    if has(n,'nghien cuu khoa hoc|nckh') and has(n,'chua co kinh nghiem|bat dau tu dau|nen bat dau') and not has(n,'han nop|lich|dang ky|quy che|quy dinh|dieu kien|hoc bong'):
        return reply('Bạn có thể bắt đầu từ một đề tài nhỏ, chưa cần có kinh nghiệm nghiên cứu.\n\n1. Chọn một chủ đề mình quan tâm và đọc vài bài nghiên cứu nhập môn.\n2. Trao đổi với giảng viên có hướng nghiên cứu phù hợp; hỏi về nhóm nghiên cứu hoặc đề tài sinh viên.\n3. Xác định một câu hỏi nhỏ, dữ liệu cần có và cách đánh giá kết quả.\n4. Làm thử một thí nghiệm hoặc prototype, ghi lại phương pháp và kết quả.\n\nBạn học ngành nào và quan tâm chủ đề gì? Mình sẽ giúp bạn xác định bước đầu cụ thể hơn.', 'research_starter_guidance')
    if has(n,'thi cuoi ky|thi hoc ky|sap thi') and has(n,'chua hoc|chua on|mat goc|khong kip') and has(n,'nen|lam gi|lam sao') and not has(n,'lich thi|ngay thi|quy che|hoan thi'):
        return reply('Hãy ưu tiên các môn thi sớm và những nội dung có trọng số điểm cao.\n\n1. Liệt kê các môn, ngày thi, dạng đề và kiến thức cần ôn.\n2. Bắt đầu từ đề cương, bài tập mẫu và đề cũ; tự làm trước khi xem lời giải.\n3. Ghi lại lỗi sai, ôn lại phần yếu và làm đề có giới hạn thời gian.\n4. Chừa thời gian ngủ và ôn lại trước mỗi buổi thi.\n\nBạn còn bao nhiêu ngày và phải thi những môn nào? Mình sẽ giúp chia lịch ôn phù hợp.', 'exam_preparation_guidance')
    if has(n,'cpa') and has(n,'tot nghiep|ra truong') and has(n,'co hoi|lieu con|co the dat') and has(n,'gioi|xuat sac') and not has(n,'hoc bong|ha hang|hoc lai|cai thien|bao nhieu tin chi|tin chi da'):
        m=re.search(r'(?i)\bCPA\s*(?:của (?:em|mình|tôi)\s*)?(?:hiện tại\s*)?(?:là\s*)?(\d(?:[,.]\d{1,2})?)(?!\d|[,.]\d)',q)
        if m:
            v=float(m[1].replace(',','.'));scope=scoped(q)
            if 0<=v<=4 and scope:
                c=verified_clause(root,47,5); target='3,60' if has(n,'xuat sac') else '3,20';rank='Xuất sắc' if has(n,'xuat sac') else 'Giỏi'
                if c and re.search(rank+r'\s*:\s*Điểm trung bình chung tích lũy từ\s*'+re.escape(target.replace(',','.'))+r'\b',c['answer'].replace(',','.'),re.I):
                    r=source_response(f'Vẫn có thể cải thiện CPA, nhưng cần biết số tín chỉ đã tính điểm và số tín chỉ còn lại để xác định khả năng đạt loại {rank}.\n\n{scope}, ngưỡng CPA của hạng {rank} bắt đầu từ {target}/4,00. Nếu các tín chỉ còn lại đều là tín chỉ mới, GPA cần đạt = (CPA mục tiêu × tổng tín chỉ tính điểm − CPA hiện tại × tín chỉ đã tính điểm) / số tín chỉ còn lại.\n\nBạn đã tích lũy bao nhiêu tín chỉ tính CPA và còn bao nhiêu tín chỉ mới? Cũng cần xét điều kiện tốt nghiệp và các trường hợp hạ hạng.','cpa_target_guidance',c);r['metadata']['advisor_intent']='cpa_target_guidance';return r,{}
    return None
