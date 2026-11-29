"""Public UET data-first routing. Source pins and publication holds remain enforced.
No roster access, no changes to experiment engines, no inferred legal approval.
"""
import re,json
from pathlib import Path
from quality import norm,clean
from decimal import Decimal
from advisor_grounded_answer import PRIVATE, UNSAFE
from advisor_source_precision import PROGRAMS, programs, public_result, src, document
from advisor_student_dialogue import label, valid_scope, scope_ctx, reply, verified_clause
from reference_knowledge import cohort_request
from advisor_public_sections import read_source,outcomes_v2
from advisor_evidence import fresh_ledger
from advisor_course_reference import catalog, eligible, excluded, read_rows, CODE, name_matches
from advisor_curriculum_overview import grouped_rows
from quality_routes import source_response

SCHOLARSHIP_PIN='e1ec32e90a93b940dab8c73dc90c5f50d1f16f2b3e00b701d42af0eda312dfaf'
PAIR=re.compile(r'(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)')
def has(n, pattern):return bool(re.search(r'\b(?:'+pattern+r')\b',n))
def safe(q,prior):
    n=norm(q)
    return 5<=len(q)<=700 and not PRIVATE.search(n) and not UNSAFE.search(n) and not re.search(r'https?://|\S+@\S+|[<>]',q) and prior.get('kind') not in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent')
def result(text,sources,tag,ctx=None):
    r,_=public_result(text,sources,tag);r['metadata']['inference_source']='deterministic_uet_reference'
    url=next((v.get('source_url') for v in sources if v.get('source_url')),None)
    if url:r['metadata']['source_url']=url
    return r,ctx or {}
def course_docs(root,p,y):
    c=catalog(root);ex=c.get('owner_excluded_documents',[])
    for r in c['records']:
        if r.get('program_identifier') not in (p,'mmtthdl' if p=='mmtttdl' else p) or not eligible(r,y) or excluded(r,ex):continue
        t,h=read_source(root,r['content_path'],r['content_sha256'],r['doc_id']);yield r,t,dict(src(r['content_path'],h),source_url=r.get('source_url'))
def total(root,p,y):
    from advisor_student_dialogue import route as dialogue
    return dialogue(root,f'Ngành {label(p)} QH-{y} tổng số tín chỉ là bao nhiêu?',{})
def study(root,q,n,prior):
    named=programs(q); y=cohort_request(q); old=valid_scope(prior)
    if not named and y and re.match(r'^(?:nganh )?ai k(?:6[7-9]|7[01]) tong\b',n):named={'artificial-intelligence'}
    if old and y and not named and re.fullmatch(r'(?:a )?(?:minh|em|toi) nham (?:khoa )?k(?:6[7-9]|7[01]) (?:moi dung|moi phai|nhe)',n):
        p=prior.get('home_program',prior['program']);ctx=scope_ctx(p,y);ctx.update(home_program=p,home_cohort=y,focus='total')
        return reply(f'Mình đã cập nhật khóa của bạn: ngành {label(p)}, QH-{y}.','academic_scope_saved',ctx)
    if old and re.fullmatch(r'tong (?:tc|tin chi)',n):
        f=total(root,prior['program'],prior['cohort'])
        if f:return f[0],dict(prior,focus='total')
    if len(named)==1 and y and has(n,'how many credits') and not has(n,'hoc phi|hoc bong|tien quyet|hoc lai'):
        return total(root,next(iter(named)),y)
    # Explicit self-declaration, both word orders. Preserve original profile separately.
    intro=has(n,'em|minh|toi') and re.match(r'^(?:em|minh|toi) (?:dang )?(?:hoc|la sinh vien)\b',n)
    if intro and len(named)==1 and y and not has(n,'bao nhieu|muon|can|nen|hoi|cpa|gpa|hoc phi|hoc bong|tot nghiep|tich luy|nhung|so sanh|tien quyet|mon nao|hoc phan|khong|chua|gi') and not re.search(r'\bmay tin chi\b',n):
        p=next(iter(named));tail=n
        for a in PROGRAMS[p]:tail=re.sub(r'\b'+re.escape(a)+r'\b',' ',tail)
        tail=re.sub(r'\b(?:em|minh|toi|dang|hoc|la|sinh vien|nganh|uet|k6[7-9]|k7[01]|khoa|qh|20\d{2})\b',' ',tail)
        if tail.strip():return None
        ctx=scope_ctx(p,y);ctx.update(home_program=p,home_cohort=y,focus='total')
        return reply(f'Bạn học ngành {label(p)}, khóa QH-{y}. Bạn muốn tra cứu thông tin gì về chương trình?', 'academic_scope_saved',ctx)
    if has(n,'hoc phi|hoc bong|tuyen sinh|diem chuan|cpa|gpa|thac si|tien si|chuyen nganh|quy che|chung chi|ngoai ngu|hoc lai|cai thien|nam hoc'):return None
    if len(named)>1:return None
    p=next(iter(named),None) or (prior['program'] if old else None)
    cy=y or (prior['cohort'] if old else None)
    returning=old and has(n,'quay lai|tro lai') and has(n,'ban dau|luc dau|chuong trinh cua minh|chuong trinh cua em|chuong trinh cua toi|nganh cua minh|nganh cua em|nganh cua toi|nganh minh|nganh em|nganh toi') and not named and not y
    if returning:p=prior.get('home_program',p);cy=prior.get('home_cohort',cy)
    if not p or not cy:return None
    ctx=scope_ctx(p,cy)
    if old:
        for key in ('home_program','home_cohort'):
            if key in prior:ctx[key]=prior[key]
    # New program may inherit the year only with an explicit same-cohort cue.
    if old and named and p!=prior['program'] and not y and not has(n,'cung khoa|khoa do|khoa ay|giu khoa|van khoa|khoa nhu cu'):return None
    years={1955+int(x) for x in re.findall(r'\bk(6[7-9]|7[01])\b',n)}|{int(x) for x in re.findall(r'\b(?:khoa|qh) (20\d{2})\b',n)}
    if len(years)==2 and has(n,'khac nhau|so sanh|thay doi') and (has(n,'chuong trinh dao tao|ctdt|khung chuong trinh|so tc|so tin chi') or (has(n,'chuong trinh') and not has(n,'chuan dau ra|muc tieu|viec lam|ngoai ngu|khoa luan|thuc tap|tien quyet|hoc phan|mon hoc'))):
        from advisor_curriculum_overview import compare_structure
        a,b=sorted(years);return compare_structure(root,f'So sánh cấu trúc chương trình đào tạo ngành {label(p)} khóa {a} và khóa {b}')
    if len(years)>1:return None
    if len(named)==1 and y and has(n,'tong tin chi|tong tc') and has(n,'ma mon|ma hoc phan') and has(n,'khoa luan'):
        nm=re.search(r'\b(?:ma mon|ma hoc phan) (.+?) (?:va|cung) (?:khoa luan|do an)',n)
        if nm and len(nm[1])<=70:
            from advisor_curriculum_focused import focused
            parts=[total(root,p,y),study(root,f'Mã môn {nm[1]} của ngành {label(p)} QH-{y}',norm(f'Mã môn {nm[1]} của ngành {label(p)} QH-{y}'),{})]
            thesis=focused(root,p,y,'Khóa luận tốt nghiệp','thesis')
            if thesis:parts.append((thesis,{}))
            answers=[];sources=[]
            for title,v in zip(('Tổng tín chỉ','Mã học phần','Khóa luận'),parts):
                if v:answers.append('**'+title+'**\n'+v[0]['answer']);sources.extend(v[0]['metadata'].get('advisor_sources',[]))
                else:answers.append('**'+title+'**: chưa đọc được nguồn đúng phạm vi.')
            if sources:return result('\n\n'.join(answers),list({s['source_path']:s for s in sources}.values()),'curriculum_compound_reference',ctx)
    if len(named)==1 and y and has(n,'tong') and re.search(r'\b\d{2,3} hay \d{2,3} (?:tc|tin chi)\b',n):
        return total(root,p,y)
    if old and has(n,'con bao nhieu|con may|con thieu'):
        m=re.search(r'\b(?:hoc xong|da tich luy|tich luy duoc|hoan thanh|(?:minh|em|toi) (?:da )?co) (\d{1,3}) (?:tin chi|tc)\b',n)
        if m:
            f=total(root,p,cy)
            if f:
                r,_=f;ts=re.findall(r'co (\d+) tin chi',norm(r['answer']))
                if len(ts)==1:
                    t=int(ts[0]);done=int(m[1]);ctx['focus']='total'
                    if done>t:return reply('Số tín chỉ bạn nhập lớn hơn tổng chương trình; cần kiểm tra những tín chỉ thực sự được công nhận.', 'academic_scope_question',ctx)
                    r['answer']=f'Nếu cả {done} tín chỉ đã tích lũy đều thuộc CTĐT ngành {label(p)} QH-{cy}, bạn còn **{t-done} tín chỉ** ({t} − {done}).\n\nCần kiểm tra riêng môn bắt buộc, nhóm tự chọn và các điều kiện tốt nghiệp.';return r,ctx
    if (old and has(n,'tich luy|tong|chuong trinh') and has(n,'bao nhieu|may') and not has(n,'mon|hoc phan|khoa luan|do an|tien quyet|khoi kien thuc|da tich luy|con lai')) or (old and (returning or has(n,'xem|tra cuu')) and (y or named or returning) and not has(n,'khoa luan|do an|mon|hoc phan|chuan dau ra|dinh huong|khoi kien thuc')) or (len(named)==1 and y and has(n,'tong') and has(n,'bn') and has(n,'tc|tin chi')):
        f=total(root,p,cy)
        if f:ctx['focus']='total';return f[0],ctx
    if (has(n,'data engineer|ky su du lieu') and has(n,'hoc phan|mon hoc') and has(n,'uu tien|nen hoc')) or (has(n,'business analyst|embedded engineer|ky su he thong nhung') and has(n,'nen|uu tien|nen tang') and has(n,'muon lam|hoc phan|mon hoc|ky nang')):
        from advisor_curriculum_focused import focused
        r=focused(root,p,cy,q,'career')
        if r:return r,ctx
    if returning and has(n,'khoa luan|do an'):
        from advisor_curriculum_focused import focused
        r=focused(root,p,cy,q,'thesis');return (r,ctx) if r else None
    # Lookup by literal course name or reverse prerequisite, never generic semantic hits.
    reverse=has(n,'tien quyet') and has(n,'nhung mon|cac mon|nhung hoc phan|cac hoc phan') and bool(CODE.search(q)) and has(n,'yeu cau|lam tien quyet|la tien quyet')
    name=re.search(r'\b(?:mon|hoc phan) (.+?) (?:cua|trong|thuoc)\b',n) if has(n,'ma hoc phan|ma mon') else None
    if not name:name=re.search(r'\b(?:ma mon|ma hoc phan) (.+?)(?: la gi| la bao nhieu|$)',n)
    if not name and len(named)==1 and y:
        # Course name + 'mã gì/j' is a lookup, not a generic study request.
        tail=n
        for a in PROGRAMS[p]:tail=re.sub(r'\b'+re.escape(a)+r'\b',' ',tail)
        tail=re.sub(r'\b(?:k6[7-9]|k7[01]|qh|khoa|nganh|20\d{2})\b',' ',tail)
        name=re.fullmatch(r'\s*(?:mon |hoc phan )?(.{3,70}?) ma (?:gi|j)\s*',tail)

    mandatory=has(n,'bat buoc') and has(n,'liet ke|danh sach|cac mon|cac hoc phan') and not CODE.search(q)
    explicit_code=CODE.search(q) or re.search(r'\bUET\.[A-Z]{2,8}\d{4}\b',q,re.I)
    fake=bool(explicit_code) and has(n,'bat buoc|tu chon') and has(n,'co phai|thuoc')
    if not (reverse or name or mandatory or fake):return None
    docs=list(course_docs(root,p,cy));sources=[];blocks=[];code=explicit_code.group().upper() if explicit_code else None
    if reverse and p=='cntt' and code and not has(n,'clc|chat luong cao|tt 23|nhat ban|dmktkt|chuan quoc te|va ma|va tin chi') and len(set(CODE.findall(q.upper())))==1:
        from reviewed_sources import curriculum_table,reply as reviewed_reply
        try:
            rec,table=curriculum_table(root,cy)
            # Only the matching reviewed edition, never use it to hide another active edition.
            if len(docs)==1 and docs[0][0]['content_path']==rec['source_path']:
                if code not in table:
                    text=f'Không tìm thấy mã {code} trong bảng CTĐT CNTT QH-{cy} đã đối chiếu; không dùng mã của khóa khác.'
                else:
                    names={v['code']:v['name_excerpt'] for v in read_rows(docs[0][1],docs[0][0]['collection']=='official_uet_extractions') if v.get('code')}
                    hits=[(c,tc) for c,(tc,pre) in table.items() if code in pre]
                    text=f'Trong CTĐT CNTT QH-{cy}, '+(f'**{len(hits)} học phần** có {code} trong cột tiên quyết:\n\n'+'\n'.join(f'- {c} — {names[c]} ({tc} tín chỉ)' if c in names else f'- {c} ({tc} tín chỉ)' for c,tc in hits) if hits else f'bảng đã đối chiếu không liệt kê học phần nào có {code} trong cột tiên quyết.')
                    text+='\n\nCăn cứ cột tiên quyết đã rà soát; không phải xác nhận quyền đăng ký.'
                r=reviewed_reply(rec,text,cy);r['metadata']['advisor_intent']='uet_course_index';return r,ctx
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):pass
    for rec,t,s in docs:
        rows=grouped_rows(t,rec['collection']=='official_uet_extractions') if mandatory or fake else [(None,v) for v in read_rows(t,rec['collection']=='official_uet_extractions')]
        if reverse: hits=[(g,v) for g,v in rows if code in v.get('prerequisite_codes',[])]; unknown=sum(v['prerequisite_status']=='HEADER_OR_ALIGNMENT_UNVERIFIED' for _,v in rows)
        elif name:hits=[(g,v) for g,v in rows if name_matches(v['name_excerpt'],name[1].strip())];unknown=0
        elif fake:hits=[(g,v) for g,v in rows if v['code']==code];unknown=0
        else:hits=[(g,v) for g,v in rows if has(norm(g),'bat buoc') and not has(norm(g),'tu chon|thay the')];unknown=0
        sources.append(s)
        if not hits:
            blocks.append('Chưa tìm thấy '+('quan hệ tiên quyết đã xác minh.' if reverse else 'học phần phù hợp trong các dòng đọc được.')+(f' Còn {unknown} dòng chưa xác minh được cột tiên quyết; không thể kết luận không có môn nào.' if reverse and unknown else ''));continue
        seen=set();lines=[]
        for g,v in hits:
            key=(v['code'],v['name_excerpt'],v['credits'],g)
            if key in seen:continue
            seen.add(key);lines.append(f"- {v['code'] or 'Không ghi mã'} — {v['name_excerpt']} ({v['credits']} tín chỉ)"+(f' — {g}' if fake else ''))
        blocks.append('\n'.join(lines)+(f'\n\nCòn {unknown} dòng chưa xác minh được cột tiên quyết.' if reverse and unknown else ''))
    if not sources:return None
    heading=f'Ngành {label(p)} QH-{cy}:'
    if mandatory:heading+=' Các học phần thuộc nhóm ghi rõ bắt buộc trong bảng đã đọc.'
    if reverse:heading+=f' Các học phần có ô tiên quyết ghi {code}.'
    if len(blocks)>1:blocks=[f'**Bản lưu {i+1}**\n'+b for i,b in enumerate(blocks)]
    return result(heading+'\n\n'+'\n\n'.join(blocks)+'\n\nDanh sách dựa trên các dòng đọc được, không khẳng định đầy đủ nếu bảng nguồn còn thiếu.',sources,'uet_course_index',ctx)

ADMISSION_NOTICE_SOURCES={'hsa25': ('data/raw/uet/markdown/2025/thong_bao_kiem_tra_xet_tuyen_bang_HSA_2025.md', '01767cab769a54f9195765ba4a0c2bc31a0c89175a6161fbee90d57d6075fcc4'), 'hsa26': ('data/raw/uet/markdown/2026/thong_bao_kiem_tra_du_lieu_HSA_2026.md', '17833060f8b98091b69ba7568f5d220c11ebc9f88d631d645222ac8fcf74394a'), 'nv26': ('data/raw/uet/markdown/2026/thong_bao_dang_ky_nguyen_vong_2026.md', '12745af334fcae07284b52f7c59b9499273d2538b6b72732df80e9e16f8a6efa'), 'fraud25': ('data/raw/uet/markdown/2025/thong_bao_canh_giac_cac_thong_bao_2025.md', 'e0c07ee193cfff761da2733d14e735289c2a68fa716e2d70a4fa647d695042a8'), 'nd179': ('data/raw/uet/markdown/2026/cac_nganh_ap_dung_hoc_bong_theo_nghi_dinh_179_2026.md', '7eb88a9ea004e63c5ad823d1f5b2692737788c4e36dbed2dba41bce0b1e9e90d')}

def admissions(root,q,n):
    from admission_multiyear import load,route as history,SOURCES
    ys=sorted(set(map(int,re.findall(r'\b20\d{2}\b',n))))
    if len(ys)==1 and not has(n,'thac si|tien si|hoc phi|hutech|ulis|uit|bach khoa|truong khac|so sanh'):
        y=ys[0];key=None;mode=None
        if y==2026 and has(n,'nghi dinh 179|nd 179') and has(n,'hoc bong|danh muc'):
            key='nd179';mode='list'
        elif y in (2025,2026) and has(n,'hsa|sat|du lieu xet tuyen') and has(n,'kiem tra|phan hoi|sai sot|tra cuu') and has(n,'khi nao|ngay nao|thoi gian|den het|han|luc nao|mo va dong'):
            key=f'hsa{y%100}';mode='check'
        elif y==2026 and has(n,'diem cong|cong diem') and has(n,'nhieu thanh tich|cung mon thi|nhieu giai|nhieu minh chung'):
            key='hsa26';mode='bonus'
        elif y==2026 and has(n,'nguyen vong') and has(n,'han|chot|ket thuc|ngay nao|khi nao|may gio') and has(n,'tuyen sinh|xet tuyen'):
            key='nv26';mode='deadline'
        elif y==2025 and has(n,'du hoc ngan han|giay bao gia|thong bao gia|mao danh') and has(n,'canh bao|canh giac|chuyen tien|lua dao'):
            key='fraud25';mode='fraud'
        if key:
            rel,pin=ADMISSION_NOTICE_SOURCES[key]
            if key=='nd179' and any(v.get('content_sha256')==pin for v in fresh_ledger(root)):
                return reply('Bản thông báo UET năm 2026 về danh mục Nghị định 179 đang được giữ ở trạng thái danh mục tham khảo, chưa đủ điều kiện trả lời chính thức. Cần đối chiếu danh mục công bố và Nghị định 179/2026/NĐ-CP; chưa thể xác nhận số ngành hoặc quyền hưởng học bổng.','uet_policy_scholarship_source_hold')
            t,h=read_source(root,rel,pin);lines=[clean(v).replace('_','').strip() for v in t.splitlines()];a=None
            if mode=='check':
                sec=re.search(r'(?ims)^#\s*\*\*3[.,]\s*Thời gian kiểm tra và phản hồi.*?\n(.*?)(?=^#\s*\*\*4[.,])',t)
                if sec:
                    date_lines=[clean(v).replace('_','').strip('- ').rstrip('. ') for v in sec[1].splitlines() if re.search(r'\d{1,2}/\d{1,2}/20\d{2}',v)]
                    if len(date_lines)==1:a=f'Thông báo kiểm tra dữ liệu HSA/SAT năm {y}: **{date_lines[0]}**. Đây là thời gian kiểm tra/phản hồi dữ liệu, không phải hạn đăng ký nguyện vọng.'
            elif mode=='bonus':
                hs=[v.strip('- ') for v in lines if 'voi cung mon thi dat giai' in norm(v) or 'tong diem cong bao gom' in norm(v)]
                if len(hs)==2:a='Theo lưu ý cộng điểm tuyển sinh năm 2026:\n\n'+'\n'.join('- '+v for v in hs)
            elif mode=='deadline':
                hs=re.findall(r'kết thúc vào (\d{1,2}h\d{2} ngày \d{1,2}/\d{1,2}/20\d{2})',t)
                if len(hs)==1:a=f'Hạn đăng ký, điều chỉnh và bổ sung nguyện vọng đại học năm 2026 trên Hệ thống tuyển sinh của Bộ GD&ĐT là **{hs[0]}**.'
            elif mode=='fraud':
                hs=[v.strip('- ') for v in lines if norm(v).startswith(('truong khong to chuc cac chuong trinh du hoc ngan han','nha truong khong cu bat ky','canh giac khong cung cap thong tin ca nhan'))]
                if len(hs)==3:a='UET từng cảnh báo thông báo giả mạo trong tuyển sinh 2025:\n\n'+'\n'.join('- '+v for v in hs)+'\n\nKhông chuyển tiền theo giấy báo không rõ nguồn gốc; kiểm tra qua kênh chính thức của trường.'
            elif mode=='list':
                counts=re.findall(r'\b(\d+/\d+) ngành đào tạo trình độ đại học',t);codes=re.findall(r'(?m)^\|\d+\.\|(CN\d+)\|([^|]+)\|([^|]+)\|',t)
                if len(counts)==1 and len(codes)==int(counts[0].split('/')[0]) and len({x[0] for x in codes})==len(codes):
                    asked=set(re.findall(r'\bCN\d+\b',q.upper()));wanted=programs(q)
                    if asked:
                        hits=[(c,clean(name),clean(code)) for c,name,code in codes if c in asked]
                        if len(asked)==1 and len(hits)==1:
                            c,name,code=hits[0]
                            if wanted:
                                official, _ = load(root,2026,fresh_ledger(root))
                                matches=[v for v in official if v[0]==c]
                                if len(matches)!=1 or programs(matches[0][1])!=wanted:return None
                            # CN20 name is split across two source rows; keep exact code/program text.
                            a=f'Có. Mã xét tuyển **{c}**, {name}, mã ngành {code}, thuộc danh mục UET công bố năm 2026.'
                        elif len(asked)==1 and not hits:a='Mã xét tuyển được hỏi không có trong danh mục UET công bố năm 2026.'
                    elif not wanted and has(n,'bao nhieu|so nganh'):a=f'Theo thông báo tuyển sinh UET năm 2026, **{counts[0]} ngành** thuộc danh mục áp dụng chính sách học bổng theo Nghị định 179/2026/NĐ-CP.'
                    if a:a+=' Thuộc danh mục không đồng nghĩa mọi sinh viên được cấp học bổng.'
            if a:return result(a,[src(rel,h)],'uet_admission_notice')
    if has(n,'dai hoc va sau dai hoc|dai hoc lan sau dai hoc|dai hoc thac si va tien si') and has(n,'dao tao|bac|trinh do') and has(n,'ra sao|nhu the nao|tong quan|nhung bac|nhung trinh do|cac bac') and not has(n,'hoc phi|hoc bong|dieu kien|chuan dau ra|chuyen tiep|so sanh|thoi han|dang ky') and ys in ([],[2026]):
        from advisor_public_sections import PG,PINS
        rows,ug=load(root,2026,fresh_ledger(root));t,h=read_source(root,PG,PINS[PG],git=True)
        if not all(x in norm(t) for x in ('tuyen sinh bac thac si','tuyen sinh bac tien si','thoi gian dao tao chuan 2 nam','03 nam doi voi nguoi co bang thac si','04 nam doi voi nguoi chua co bang thac si')):return None
        return result(f'UET có ba bậc đào tạo trong thông tin tuyển sinh năm 2026:\n\n- **Đại học:** bảng điểm trúng tuyển có {len(rows)} ngành/chương trình kỹ thuật và công nghệ. Thời lượng tùy CTĐT.\n- **Thạc sĩ:** thời gian chuẩn 2 năm theo thông báo sau đại học.\n- **Tiến sĩ:** thời gian chuẩn 3 năm nếu đã có bằng thạc sĩ, 4 năm nếu chưa có bằng thạc sĩ.\n\nSau đại học chú trọng nghiên cứu; cần tra riêng điều kiện, ngành và đợt tuyển sinh nếu bạn muốn đăng ký.',[ug,src(PG,h)],'uet_education_levels')
    if not has(n,'thac si|tien si|hoc phi|hoc bong') and re.search(r'\b(?:lay|lay may|lay bao nhieu) (?:may |bao nhieu )?diem\b',n) and len(ys)==1 and programs(q):
        return history('Điểm chuẩn '+q,root)
    if not has(n,'thac si|tien si|hoc phi|hoc bong|diem chuan|diem trung tuyen|chi tieu|so sanh|ctdt|chuong trinh dao tao') and (has(n,'co nhung nganh|nhung nganh dao tao|cac nganh dao tao') or (has(n,'co tuyen|co nganh') and has(n,'uet|tuyen'))):
        cy=cohort_request(q)
        if len(ys)>1 or (cy and ys and cy!=ys[0]):return None
        y=ys[0] if ys else cy or 2026
        if y not in SOURCES:return None
        rows,s=load(root,y,fresh_ledger(root));names=[v[1] for v in rows]
        if has(n,'co tuyen|co nganh') and not has(n,'co nhung nganh|cac nganh|nganh nao'):
            target=re.search(r'\b(?:co tuyen nganh|co nganh) (.+?)(?: khoa | nam | k\d{2}\b| qh | khong|$)',n)
            if not target:return None
            matches=[v for v in rows if norm(v[1])==target[1]]
            return result((f'Có: {matches[0][1]} ({matches[0][0]}), trong bảng điểm trúng tuyển năm {y}.' if matches else f'Không tìm thấy ngành được hỏi trong bảng điểm trúng tuyển đại học UET năm {y}. Không suy ra thông tin từ danh mục ngành phù hợp dự tuyển sau đại học.'),[s],'uet_admission_programs')
        return result(f'Bảng điểm trúng tuyển đại học UET năm {y} có {len(names)} ngành/chương trình:\n\n'+'\n'.join(f'- {code} — {name}' for code,name,_,_ in rows)+'\n\nĐây là danh sách trong bảng điểm trúng tuyển, không phải danh mục đầy đủ mọi bậc đào tạo.',[s],'uet_admission_programs')
    if has(n,'thac si') and has(n,'dieu kien|yeu cau') and not has(n,'tien si|hoc phi|hoc bong|xet tuyen thang|mien|quy doi') and not ys:
        from advisor_document_overview import postgraduate_conditions
        return postgraduate_conditions(root,'UET năm 2026 điều kiện dự tuyển thạc sĩ về văn bằng và ngoại ngữ là gì?')
    if ys==[2026] and has(n,'ielts') and has(n,'xet tuyen|tuyen sinh'):
        m=re.search(r'\bIELTS\s*(\d(?:[.,]\d)?)\b',q,re.I)
        if not m:return None
        from advisor_section_lookup import ADM,ADM_PIN
        t,h=read_source(root,ADM,ADM_PIN,git=True);section=t.split('**Bảng quy đổi điểm IELTS/TOEFL iBT sang thang điểm 10**',1)[1].split('**Bảng quy định mức cộng điểm',1)
        val=float(m[1].replace(',','.'));rate=None;bonus=None
        def in_range(s):
            if not re.fullmatch(r'\d(?:\.\d)?(?:-\d(?:\.\d)?)?',s):return False
            a=list(map(float,s.split('-')));return a[0]<=val<=a[-1]
        for line in section[0].splitlines():
            c=line.strip().strip('|').split('|')
            if len(c)==4 and c[0].isdigit() and in_range(c[1]):rate=c[3]
        for line in section[1].split('Ghi chú:',1)[0].splitlines():
            c=line.strip().strip('|').split('|')
            if len(c)==4 and in_range(c[0]):bonus=c[3]
        if rate and bonus:return result(f'IELTS Academic {val:g} trong tuyển sinh đại học UET 2026:\n\n- Quy đổi thành **{rate} điểm tiếng Anh (thang 10)** đối với tổ hợp có tiếng Anh.\n- Hoặc cộng **{bonus} điểm (thang 30)** đối với tổ hợp hoặc bài HSA không có tiếng Anh.\n\nChứng chỉ đủ 4 kỹ năng, còn hạn 2 năm kể từ ngày thi, không chấp nhận thi online. Không cộng đồng thời hai quyền lợi. Căn cứ mục 2.2.4.',[src(ADM,h)],'uet_ielts_table')
    return None

PUBLIC_WEB='tools/academic_advisor/supplement_uet_public_services_2026.json'
PUBLIC_WEB_PIN='348c04a1df8867e135e497c03965b23cecc2ec61908b53da871ff2aef1f7aff9'

def public_web_records(root,*ids):
    """One product-only snapshot with per-source provenance; no historical inference."""
    t,h=read_source(root,PUBLIC_WEB,PUBLIC_WEB_PIN);d=json.loads(t)
    if d['schema']!='chronoreg-public-web-facts-v1':raise ValueError('wrong schema')
    from advisor_evidence import fresh_ledger as checked_ledger
    holds=checked_ledger(root);rows=[];sources=[]
    for key in ids:
        rec=d['records'][key];url=rec['url'];ident='uet-public-web-'+key
        if any(x.get('doc_id')==ident or x.get('source_url')==url or x.get('evidence_reference')==url for x in holds):raise ValueError('held web source')
        if not url.startswith('https://uet.edu.vn/') or rec['observed']!='2026-11-29':raise ValueError('invalid snapshot provenance')
        rows.append(rec);sources.append(dict(src(PUBLIC_WEB,h),source_url=url,doc_title=rec['title'],doc_id=ident,source_qualification=rec['qualification'],observed_date=rec['observed']))
    return rows,sources

def public_services(root,q,n):
    if has(n,'vstep|ielts|toefl|chung chi ngoai ngu|chung chi tieng anh') and has(n,'chuan dau ra|cdr') and has(n,'cap nhat|nop|cong nhan|lam the nao|lam gi|thu tuc') and not has(n,'tuyen sinh|thac si|tien si|hoc phi|hoc bong|quy doi|mien thi|mien hoc|so sanh|hieu luc|truong khac'):
        cy=cohort_request(q);ys=set(map(int,re.findall(r'\b20\d{2}\b',n)))
        if cy not in (None,2024,2025) or ys-({cy} if cy else set()):return None
        keys=('language_k69','language_k70') if cy is None else ('language_k69' if cy==2024 else 'language_k70',)
        rows,sources=public_web_records(root,*keys)
        a='Để cập nhật chuẩn đầu ra ngoại ngữ, cần nộp minh chứng phù hợp CTĐT và được Phòng Đào tạo kiểm tra. Chuẩn đầu ra và công nhận miễn học/thi là hai việc khác nhau.\n\n'
        for rec in rows:a+=f'- K{rec["cohort"]-1955}: {rec["rule"]} Hạn đầu khóa: {rec["deadline"]}.\n'
        a+='\nKhông dùng lại biểu mẫu đầu khóa như hướng dẫn nộp hiện nay. Hãy liên hệ '+rows[0]['contact']+' để xác nhận cách nộp, địa điểm tiếp nhận và việc cập nhật. Chưa xác minh được kênh nộp hiện tại dành riêng cho trường hợp của bạn.'
        if cy is None:a+=' Bạn thuộc khóa nào?'
        return result(a,sources,'uet_language_submission')
    # Historical questions must go to the historical source owner; a page date is not an effective date.
    if re.search(r'\b20\d{2}\b',n) or has(n,'nam hoc|quy che|quyet dinh|qd|hieu luc|thac si|tien si|tuyen sinh|so sanh nam|trung tuyen|nguoi khac|ngay truoc|truoc day|gia su'):return None
    if has(n,'phong dao tao|pdt') and has(n,'phong cong tac sinh vien|phong ctsv') and has(n,'khac nhau|phan biet|chuc nang|nhiem vu'):
        (dt,sv),sources=public_web_records(root,'training_office','student_office')
        return result('Hai phòng đảm nhiệm các nhóm công việc khác nhau:\n\n- **Phòng Đào tạo:** '+dt['function']+'\n- **Phòng Công tác sinh viên:** '+sv['function']+'\n\nMột số thủ tục cần phối hợp cả hai phòng; căn cứ các trang giới thiệu đơn vị của UET được đối chiếu ngày 29/11/2026.',sources,'uet_organization_index')
    if has(n,'nckh|nghien cuu khoa hoc') and has(n,'nam nhat|nam thu nhat|nam 1|tan sinh vien') and has(n,'tham gia|duoc lam|duoc nghien cuu') and not has(n,'hoc bong|thay the|diem thuong|dang ky|han nop|dieu kien chinh thuc'):
        (rec,),sources=public_web_records(root,'research')
        return result('Có thể bắt đầu nghiên cứu ngay từ năm nhất. '+rec['fact']+' Bạn có thể hỏi giảng viên hoặc Khoa/Viện về nhóm nghiên cứu phù hợp. Bản tin phản ánh hoạt động thực tế, không thay thế điều kiện đăng ký của từng chương trình.',sources,'uet_research_participation')
    if not has(n,'xin|cap lai|lam lai|mat the|lam mat|that lac|lam gi|lam nhu the nao|thu tuc|o dau|nhu the nao|bao lau|thoi han|khi nao|dang ky|nop o dau'):return None
    patterns={'certificate':'giay xac nhan sinh vien|giay xac nhan la sinh vien|giay chung nhan sinh vien','card':'the sinh vien|the sv','transcript':'xin cap bang diem|xin bang diem|cap bang diem','exam_review':'xem lai bai thi|phuc khao','exam_delay':'hoan thi','conduct_certificate':'giay xac nhan diem ren luyen|xac nhan diem ren luyen','temporary_diploma':'giay chung nhan tot nghiep tam thoi|giay tot nghiep tam thoi'}
    hits=[key for key,pat in patterns.items() if has(n,pat)]
    if len(hits)!=1:return None
    if hits[0]=='card' and not has(n,'cap lai|lam lai|mat|that lac|hong'):return None
    if has(n,'hoc bong|hoc phi|bao luu|thay the|chuyen nganh|mien giam|phi bao nhieu|le phi|mat bao nhieu tien'):return None
    (rec,office),sources=public_web_records(root,'services','student_office')
    item=rec['items'][hits[0]]
    lines=[f'**{item["label"]}** — hướng dẫn trên website UET đối chiếu ngày 29/11/2026:','',*[f'{i}. {x}' for i,x in enumerate(item['steps'],1)],'',f'StudentHub: {rec["portal"]}.']
    if item['timing']:lines.append(item['timing'])
    if item['collection']:lines.append('Trang thủ tục ghi '+rec['service_point']+'; trang Phòng Công tác sinh viên ghi '+office['contact']+' Hai trang chưa thống nhất địa điểm tiếp nhận. Hãy kiểm tra thông báo trong StudentHub hoặc hỏi bộ phận tiếp người học trước khi đến.')
    return result('\n'.join(lines),sources,'uet_public_service')

def org(root,q,n):
    from advisor_public_sections import ORG,PINS
    if has(n,'thanh lap|ra doi') and has(n,'uet|truong dai hoc cong nghe') and has(n,'ngay|nam|quyet dinh|khi nao') and not has(n,'khoa|vien|phong|so sanh|hutech|ulis|uit|bach khoa|truong khac'):
        rel='data/raw/uet/markdown/2026/Gioi_thieu_viec_lam.md';t,h=document(root,rel)
        m=re.search(r'được thành lập theo Quyết định số (\S+) ngày (\d{2}/\d{2}/\d{4}) của Thủ tướng',t)
        if m:return result(f'Trường Đại học Công nghệ, ĐHQGHN được thành lập ngày **{m[2]}**, theo Quyết định **{m[1]}** của Thủ tướng Chính phủ.',[src(rel,h)],'uet_institution_history')
    if not has(n,'khoa va vien|khoa vien|co so hoc tap|dia chi lien he|dia chi cua truong'):return None
    t,h=read_source(root,ORG,PINS[ORG],git=True)
    if has(n,'khoa va vien|khoa vien'):
        names=list(dict.fromkeys(x.strip('* ').removeprefix('Giới thiệu ') for x in re.findall(r'^# (.+)$',t,re.M) if re.match(r'(?:\*\*)?(?:Khoa|Viện|Giới thiệu Viện)\b',x)))
        if not names:return None
        answer='Các khoa, viện được giới thiệu trong tài liệu UET lưu trữ năm 2026:\n\n'+'\n'.join('- '+x for x in names)+'\n\nDanh sách phản ánh tài liệu lưu trữ, chưa xác nhận là cơ cấu đầy đủ hiện hành.'
    else:
        if '144 Xuan Thuy' .lower() not in norm(t):return None
        if not re.search(r'\b20\d{2}\b',n) and not has(n,'nam hoc|truoc day|ngay truoc'):
            try:
                (campus,dt),sources=public_web_records(root,'campus','training_office')
                if has(n,'dia chi lien he|dia chi cua truong'):
                    a='Trang Phòng Đào tạo UET ghi: '+dt['contact']+' Địa chỉ trụ sở trên website là nhà UET2, Khu đô thị ĐHQGHN tại Hòa Lạc. Đây là thông tin liên hệ, không phải lịch phân bổ lớp.'
                else:
                    a='UET có địa điểm tại **144 Xuân Thủy, Cầu Giấy, Hà Nội** và **cơ sở Hòa Lạc**. Thông tin UET ngày 14/08/2026 nêu kế hoạch học tập tại Hòa Lạc của sinh viên '+campus['cohort']+' năm học '+campus['academic_year']+'. Không suy ra tất cả sinh viên các khóa đều học ở cùng một địa điểm; hãy xem thời khóa biểu của mình.'
                return result(a,sources+[src(ORG,h)],'uet_organization_index')
            except (OSError,ValueError,KeyError,TypeError):pass
        answer='Tài liệu giới thiệu các khoa, viện ghi địa chỉ **144 Xuân Thủy, Cầu Giấy, Hà Nội**. Đây là địa chỉ liên hệ trong bản lưu; mình chưa có danh sách đầy đủ các cơ sở học tập và lịch phân bổ lớp theo cơ sở.'
    return result(answer,[src(ORG,h)],'uet_organization_index')

def scholarship(root,q,n):
    from scholarship import scoped_rate
    if has(n,'1931') and (has(n,'hoc bong|kkht|ket qua') and has(n,'ap dung|xet vao|xet hoc ky|tai sao|nam 2023')):
        rel='data/raw/uet/markdown/2026/Quy_dinh_xet_hoc_bong_kkht_2026.md';t,h=read_source(root,rel,SCHOLARSHIP_PIN)
        match=re.search(r'(?im)^Quy định này có hiệu lực thi hành kể từ ngày ký[^\n]+',t)
        if match and all(x in norm(match[0]) for x in ('hoc ky i nam hoc 2026 2027','hoc ky ii nam hoc 2025 2026')):
            return result('Điều 9 QĐ 1931 ghi: '+clean(match[0])+'\n\nVì vậy kết quả HKII 2025–2026 được xét theo phạm vi HKI 2026–2027. Không dùng văn bản này để tự xác nhận kết quả xét học bổng năm 2023; cần xem văn bản áp dụng trong kỳ đó.',[src(rel,h)],'scholarship_effective_period')
    rate=scoped_rate(root,q)
    if rate:return result(rate[0],rate[1],'uet_scholarship_rate')
    if not has(n,'hoc bong|kkht') or has(n,'thac si|tien si|tuyen sinh|tai tro|hoc bong chinh phu|so sanh|mien|giam|chua biet nam hoc|chua noi nam hoc'):return None
    instruments=set(re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n))
    if instruments-{'1931','4618'} or len(instruments)>1:return None
    ys={int(x) for x in re.findall(r'\b20\d{2}\b',n)}
    if has(n,'nhung loai hoc bong|cac loai hoc bong') and not (instruments-{'4618'} or ys-{2024}) and not has(n,'kkht|khuyen khich hoc tap|loai kha|loai gioi|loai xuat sac'):
        from advisor_source_precision import document
        rel='data/raw/uet/markdown/2024/Quy_dinh_ve_hoc_bong_2024.md';t,h=document(root,rel)
        required=('hoc bong khuyen khich hoc tap','hoc bong chinh sach','hoc bong chinh phu','hoc bong theo hiep dinh','hoc bong tu cac to chuc')
        if all(v in norm(t) for v in required):return result('Theo quy định học bổng ĐHQGHN năm 2024, sinh viên có thể gặp các nhóm: học bổng khuyến khích học tập; học bổng theo chương trình đặc thù; học bổng chính sách xã hội; học bổng Chính phủ hoặc theo Hiệp định; học bổng từ tổ chức, cá nhân tài trợ. Điều kiện và đợt mở cụ thể tại UET cần xem thông báo tương ứng.',[src(rel,h)],'uet_scholarship_types')
        return None
    if ys=={2024} and not instruments-{'4618'} and has(n,'ky cuoi|hoc ky cuoi') and not has(n,'quy dinh|quyet dinh|qd'):
        from advisor_scholarship_reference import route as sr
        return sr(root,'Theo quy định học bổng năm 2024 học kỳ cuối xét '+('điểm rèn luyện toàn khóa hay theo kỳ?' if has(n,'ren luyen') else 'CPA toàn khóa hay GPA học kỳ?'),{})
    if ys not in (set(),{2026},{2026,2027}) or has(n,'4618|3626|quy dinh cu|truoc day'):return None
    if has(n,'quy hoc bong|tro cap xa hoi|hoc bong chinh sach|chinh sach uu dai') and (ys in ({2026},{2026,2027}) or instruments=={'1931'}):
        rel='data/raw/uet/markdown/2026/Quy_dinh_xet_hoc_bong_kkht_2026.md';t,h=read_source(root,rel,SCHOLARSHIP_PIN)
        lines=[clean(x) for x in t.splitlines()]
        if has(n,'quy hoc bong') and has(n,'toi thieu|phan tram|bao nhieu'):
            hits=[v for v in lines if 'toi thieu bang' in norm(v) and 'nguon thu hoc phi' in norm(v) and re.search(r'\d+%',v)]
            if len(hits)==1:return result('Theo Điều 6 QĐ 1931 năm 2026: '+hits[0],[src(rel,h)],'uet_scholarship_fund')
        if has(n,'tro cap xa hoi|hoc bong chinh sach|chinh sach uu dai') and has(n,'xet|cap|duoc'):
            hits=[v for v in lines if 'van duoc xet cap hoc bong khuyen khich hoc tap' in norm(v) and 'tro cap xa hoi' in norm(v)]
            if len(hits)==1:return result('Có, nếu đáp ứng các điều kiện xét cấp. Theo Điều 7 khoản 5 QĐ 1931 năm 2026: '+hits[0],[src(rel,h)],'uet_scholarship_policy_overlap')
    if not has(n,'dieu kien|tieu chi|gpa|cpa|ren luyen|hoc cai thien|hoc lai|diem thi lan|diem thi lan nao|xet theo|loai hoc bong|nhung loai hoc bong|xet the nao|xet nhu the nao|cach xet'):return None
    rel='data/raw/uet/markdown/2026/Quy_dinh_xet_hoc_bong_kkht_2026.md'
    t,h=read_source(root,rel,SCHOLARSHIP_PIN)
    required=('15 tin chi','diem ren luyen toan khoa','lan thu nhat','thay the cho cac van ban','tu loai kha tro len','khong bi ky luat tu muc khien trach','muc thap hon')
    if not all(x in norm(t) for x in required):return None
    lead='Theo QĐ 1931/QĐ-ĐHCN ngày 07/08/2026, áp dụng từ học kỳ I năm học 2026–2027 (xét kết quả học kỳ II năm học 2025–2026):\n\n'
    if has(n,'gpa|cpa|diem thi lan|hoc cai thien|hoc lai|xet theo') and not has(n,'ren luyen|dieu kien|tieu chi'):
        a='Xét theo GPA học kỳ và điểm rèn luyện; riêng kỳ cuối dùng CPA và điểm rèn luyện toàn khóa. Điểm xét học bổng lấy điểm thi, kiểm tra hết môn lần thứ nhất, gồm cả học phần học lại, cải thiện và tự chọn tự do trong phạm vi văn bản. Học kỳ hè được tính vào học kỳ II. (Điều 5 khoản 4, Điều 7 khoản 4).'
    else:
        a='Sinh viên đại học chính quy trong thời gian đào tạo chuẩn, học tập và rèn luyện từ loại khá trở lên, không bị kỷ luật từ khiển trách trở lên trong kỳ xét. Thông thường phải hoàn thành ít nhất 15 tín chỉ trong kỳ xét; kỳ cuối có quy định riêng.\n\n- Loại khá: học tập và rèn luyện từ khá.\n- Loại giỏi: học tập từ giỏi, rèn luyện từ tốt.\n- Loại xuất sắc: cả hai xuất sắc.\n\nMức xét theo kết quả thấp hơn; nếu rèn luyện chỉ loại khá thì mức xét tối đa là khá, dù GPA cao. Có đủ tiêu chí không đảm bảo được cấp vì còn số suất. (Điều 4, 5, 7 và 8).'
    return result(lead+a,[src(rel,h)],'uet_scholarship_2026')

def fee(root,q,n):
    from tuition import postgraduate_rate
    pg=postgraduate_rate(root,q)
    if pg:return result(pg[0],pg[1],'uet_postgraduate_fee') if pg[1] else reply(pg[0],'uet_postgraduate_fee_source_hold')
    if not has(n,'hoc lai|hoc phi|dinh muc') or has(n,'hoc bong|thac si|tien si|bang kep|mien|giam|nop|rut hoc phan|hoan tra'):return None
    pairs=[(int(a),int(b)) for a,b in PAIR.findall(q)]
    if not pairs or any(b!=a+1 for a,b in pairs):return None
    ys=sorted({a for a,b in pairs});cy=cohort_request(q)
    if not cy:
        m=re.search(r'\bkhoa (20\d{2})\b',n);cy=int(m[1]) if m else None
    if len(ys)>1 and has(n,'thay doi|so sanh|tang|chenh lech') and not cy:return reply('Học phí thay đổi theo khóa tuyển sinh, chương trình và năm học. Bạn muốn so sánh mức học lần đầu hay học lại, của khóa và loại chương trình nào?','uet_fee_scope')
    if not cy or not has(n,'chuong trinh chuan|ctdt chuan|he chuan') or has(n,'dmktkt|dinh muc kinh te ky thuat|tt 23|thong tu 23|clc|chat luong cao|nhat ban'):return None
    if not has(n,'hoc lai') or has(n,'hoc lan dau|cai thien|tu chon|du kien'):return None
    if len(ys)==1:
        # Explicit course counts, including shared suffix in "2 và 3 TC".
        nums=[int(x) for x in re.findall(r'\b(\d{1,2}) (?:tin chi|tc)\b',n)]
        shared=re.search(r'\b(?:hai mon|2 mon|hoc lai) (\d{1,2}) va (\d{1,2}) (?:tin chi|tc)\b',n)
        if shared:nums=list(map(int,shared.groups()))
        if len(nums)<2 or not has(n,'tong|tinh tien|mat bao nhieu|het bao nhieu|ton bao nhieu'):return None
        if re.search(r'\d[.,]\d+\s*(?:tín chỉ|tin chi|tc)',q,re.I) or has(n,'moi mon|moi hoc phan|khong hoc lai|khong phai|thay vi|ngoai chuong trinh'):return None
    else:
        if not has(n,'so sanh|chenh lech|tang'):return None
        nums=[]
    if any(y not in (2024,2025,2026) or cy<2023 or cy>y for y in ys) or any(not 1<=x<=30 for x in nums):return None
    from tuition import read_table,select_row
    rows=[];sources=[]
    for y in ys:
        ts,rel,h,canon=read_table(root,y)
        if any(v.get('content_sha256') in (h,canon) or rel in (v.get('source_path'),v.get('content_path')) for v in fresh_ledger(root)):return None
        cols,vals=select_row(ts,y,cy,'standard',None);rates=[v for k,v in zip(cols,vals) if 'hoc lai' in norm(k) and 'tin chi' in norm(k)]
        if len(rates)!=1 or not re.fullmatch(r'\d{1,3}(?:\.\d{3})+',rates[0]):return None
        rows.append((y,int(rates[0].replace('.',''))));sources.append(src(rel,h))
    fmt=lambda x:f'{x:,}'.replace(',','.')
    if nums:
        y,v=rows[0];a=f'Học lại {" + ".join(map(str,nums)) + " = " if len(nums)>1 else ""}{sum(nums)} tín chỉ, định mức năm học {y}–{y+1} là {fmt(v)} đồng/tín chỉ.\n\nTổng dự trù: **{fmt(sum(nums)*v)} đồng**.'
    else:a='\n'.join(f'- Năm học {y}–{y+1}: **{fmt(v)} đồng/tín chỉ**.' for y,v in rows)+f'\n\nChênh lệch năm cuối so với năm đầu: {fmt(rows[-1][1]-rows[0][1])} đồng/tín chỉ.'
    return result(f'CTĐT chuẩn QH-{cy}:\n\n'+a+'\n\nĐây là định mức học lại, không phải xác nhận số tiền thực tế phải nộp.',sources,'uet_fee_calculation')

def academic_fields(root,q,n,prior):
    pset=programs(q);cy=cohort_request(q)
    from advisor_public_sections import curriculum_identity,curriculum_implementation
    identity=curriculum_identity(root,q) or curriculum_implementation(root,q)
    if identity:return identity
    if has(n,'thac si|tien si|hoc phi|hoc bong|tuyen sinh|quy che|so sanh|tuong duong|hieu luc|hoc lai|cai thien|diem chuan'):return None
    if not pset and cy and has(n,'danh sach|liet ke|nhung nganh|cac nganh') and has(n,'ctdt|chuong trinh dao tao') and 2022<=cy<=2026:
        c=catalog(root);rows={};ex=c.get('owner_excluded_documents',[])
        for r in c['records']:
            if not eligible(r,cy) or excluded(r,ex):continue
            p=r.get('program_identifier');p='mmtttdl' if p=='mmtthdl' else p
            if not p or p in rows:continue
            try:
                _,sha=read_source(root,r['content_path'],r['content_sha256'],r['doc_id'])
            except (OSError,ValueError,KeyError):continue
            rows[p]=dict(src(r['content_path'],sha),source_url=r.get('source_url'))
        if rows:return result(f'Kho CTĐT có {len(rows)} ngành/chương trình với tài liệu phù hợp nhãn khóa QH-{cy}:\n\n'+'\n'.join('- '+label(p) for p in sorted(rows,key=label))+'\n\nĐây là phạm vi kho tài liệu, không phải danh sách tuyển sinh chính thức.',list(rows.values()),'uet_catalog_inventory')
    if not pset and cy and 2022<=cy<=2026 and has(n,'truong co nganh') and not has(n,'sau dai hoc|thac si|tien si|chuong trinh dao tao|ctdt'):
        canonical='UET '+q+(' năm '+str(cy) if not re.search(r'\b20\d{2}\b',n) else '')
        return admissions(root,canonical,norm(canonical))
    outcome_language=has(n,'ngoai ngu|tieng anh') and has(n,'chuan dau ra|chuan ngoai ngu|ngoai ngu dau ra|tieng anh dau ra|plo') and not has(n,'nop|cap nhat|mien|chung chi|quy doi|thi|cong nhan|thac si|tien si')
    jobs=has(n,'vi tri viec lam|nhom cong viec|ra truong|sau khi tot nghiep') and has(n,'viec lam|lam gi|lam nhung|lam nghien cuu vien|cong viec|nghien cuu vien') and not has(n,'hoc phan|mon hoc|uu tien|data engineer|ky su du lieu|thac si|tien si')
    if (outcome_language and not (len(pset)==1 and cy and has(n,'chuan dau ra|plo'))) or jobs:
        if has(n,'hutech|ulis|uit|bach khoa|truong khac|clc|nhat ban|chuong trinh dac thu'):return None
        old=valid_scope(prior)
        # Explicit scope wins; home is only restored on explicit return.
        returning=old and has(n,'quay lai|tro lai') and has(n,'ban dau|luc dau') and not pset and not cy
        if not pset and old:pset={prior.get('home_program',prior['program']) if returning else prior['program']}
        if not cy and old and len(pset)==1 and (returning or next(iter(pset))==prior['program']):cy=prior.get('home_cohort',prior['cohort']) if returning else prior['cohort']
        if len(pset)!=1 or not cy:
            if len(pset)==1 and not cy:
                p=next(iter(pset));return reply(f'Bạn muốn xem ngành {label(p)} của khóa tuyển sinh nào?','academic_scope_question',{'kind':'public_outcome_pending','program':p,'focus':'language' if outcome_language else 'jobs'})
            return reply('Bạn muốn tra cứu ngành nào và khóa tuyển sinh nào? Chuẩn đầu ra và vị trí việc làm có thể khác giữa các khóa.','academic_scope_question')
        p=next(iter(pset));canonical=f'Chuẩn đầu ra ngành {label(p)} QH-{cy}'
        from advisor_public_sections import catalog_rows,grouped_outcomes,parse_plo
        records=catalog_rows(root,canonical,'team_original_uploads','learning_outcomes')
        if len(records)!=1:return None
        rec=records[0];rel=rec['content_path'];t,h=read_source(root,rel,rec['content_sha256'],rec['doc_id']);source=dict(src(rel,h),source_url=rec.get('source_url'))
        if outcome_language:
            groups=grouped_outcomes(t);plos=parse_plo(t) if not groups else []
            vals=[v for _,items in groups for v in items] if groups else [v for _,v in plos]
            matched=[v for v in vals if has(norm(v),'ngoai ngu|tieng anh')]
            if not matched:return None
            text=f'Chuẩn đầu ra ngành {label(p)} QH-{cy} ghi yêu cầu ngoại ngữ:\n\n'+'\n'.join('- '+v for v in matched)+'\n\nKhông đồng nghĩa chứng chỉ cá nhân đã được công nhận.'
        else:
            # Bounded prose between numbered employment and further-study headings; never OCR matrix.
            sec=re.search(r'(?ims)^\s*\*\*\d+\.\s*Vị trí việc làm[^\n]*\n(.*?)(?=^\s*\*\*\d+\.\s*Khả năng học tập)',t)
            if not sec:return None
            plain=clean(sec[1]);groups=re.findall(r'Nhóm\s+\d+:\s*(.*?)(?=(?:[–-]\s*)?Nhóm\s+\d+:|$)',plain,re.I)
            if not groups or len(groups)>12:return None
            if has(n,'nghien cuu vien') and has(n,'co the|duoc'):
                matches=[v.strip(' –-') for v in groups if has(norm(v),'nghien cuu vien')]
                if len(matches)!=1:return None
                text=f'Có. CTĐT ngành {label(p)} QH-{cy} nêu vị trí: '+matches[0].rstrip('. ')+'.'
            else:text=f'CTĐT ngành {label(p)} QH-{cy} nêu {len(groups)} nhóm vị trí việc làm:\n\n'+'\n'.join(f'- {v.strip(" –-")}' for v in groups)
            text+='\n\nĐây là định hướng nghề nghiệp trong CTĐT, không bảo đảm tuyển dụng.'
        ctx=scope_ctx(p,cy)
        if old:
            for k in ('home_program','home_cohort'):
                if k in prior:ctx[k]=prior[k]
        return result(text,[source],'uet_outcome_reference',ctx)
    if len(pset)!=1:return None
    p=next(iter(pset))
    if has(n,'chuan dau ra|cdr') and not cy and not has(n,'ngoai ngu|tieng anh|plo|bao nhieu|tot nghiep|dieu kien|ap dung') and not re.search(r'\b20\d{2}\b|\bk\d{2}\b',n):
        if valid_scope(prior) and prior['program']==p:cy=prior['cohort']
        else:
            # Only explicitly labelled archived editions. Do not choose current legal effect.
            return reply(f'Bạn muốn xem chuẩn đầu ra ngành {label(p)} của khóa tuyển sinh nào? Chuẩn đầu ra có thể khác giữa các khóa.', 'academic_scope_question')
        return outcomes_v2(root,f'Chuẩn đầu ra ngành {label(p)} QH-{cy}')
    if has(n,'khoa nao|don vi nao|don vi chuyen mon|khoa phu trach') and has(n,'nganh|ctdt|chuong trinh dao tao') and not has(n,'lien he|dien thoai|email|thu tuc'):
        c=catalog(root);ex=c.get('owner_excluded_documents',[]);rows=[]
        for r in c['records']:
            if r.get('program_identifier')!=p or r.get('content_kind')!='overview' or excluded(r,ex):continue
            hint=r.get('cohort_hint_unverified') or '';ys=[int(v) for v in re.findall(r'20\d{2}',hint)]
            if not ys or cy and not (len(ys)==2 and ys[0]<=cy<=ys[1] or len(ys)==1 and (cy>=ys[0] if 'onward' in hint else cy==ys[0])):continue
            t,sha=read_source(root,r['content_path'],r['content_sha256'],r['doc_id'])
            m=re.findall(r'(?im)^\s*[-* ]*Đơn vị chuyên môn\s*:\s*(.+?)\s*$',t)
            if len(m)!=1:continue
            unit=clean(m[0]);
            if not re.match(r'^(Khoa|Viện|Bộ môn)\b',unit) or len(unit)>150:continue
            rows.append((unit,ys,src(r['content_path'],sha)))
        if not rows:return None
        groups={norm(x[0]) for x in rows}
        if len(groups)!=1:return result('Các bản CTĐT ghi đơn vị chuyên môn khác nhau; cần xác định đúng khóa trước khi kết luận.',[x[2] for x in rows],'uet_program_unit_conflict')
        return result(f'Theo tài liệu giới thiệu CTĐT'+(f' của khóa QH-{cy}' if cy else ' đang có trong kho')+f', ngành **{label(p)}** do **{rows[0][0]}** phụ trách về chuyên môn.',[x[2] for x in rows],'uet_program_unit')
    return None


def old_scholarship(root,q,n):
    if not has(n,'hoc bong|kkht|4618') or not has(n,'gpa|cpa|diem trung binh|diem thi lan') or has(n,'thac si|tien si|tai tro|so sanh|hieu luc|ngoai le|loai gioi|loai kha|loai xuat sac'):return None
    if not has(n,'4618|2024') or set(re.findall(r'\b20\d{2}\b',n))-{ '2024' } or set(re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n)) - {'4618'}:return None
    rel='data/raw/uet/markdown/2024/Quy_dinh_ve_hoc_bong_2024.md';t,sha=document(root,rel)
    sect=re.search(r'Học bổng cho sinh viên đại học hệ chính quy(.+?)(?=Điều 6\.)',t,re.S|re.I)
    if not sect:return None
    a=norm(sect[1]);required=('diem trung binh chung hoc tap va diem ren luyen trong hoc ky','diem thi kiem tra het mon hoc lan thu nhat','diem ren luyen toan khoa','diem trung binh chung tich luy toan khoa hoc thay cho ket qua hoc tap cua hoc ky do')
    if not all(v in a for v in required):return None
    return result('Theo **QĐ 4618/QĐ-ĐHQGHN năm 2024**, học bổng khuyến khích học tập được xét theo GPA học kỳ và điểm rèn luyện học kỳ; riêng kỳ cuối dùng CPA toàn khóa và điểm rèn luyện toàn khóa. Điểm học tập để xét học bổng lấy từ điểm thi, kiểm tra hết môn lần thứ nhất. Căn cứ Điều 5 khoản 3.2 và 3.4. Đây là nội dung văn bản năm 2024, không tự áp dụng cho kỳ khác.',[src(rel,sha)],'uet_scholarship_2024_basis')


def policy_fields(root,q,n):
    from advisor_quality_gate import scoped
    from regulation import read_articles,clause,compact,TEXT,PDF_SHA,SOURCE_URL,SCOPE_URL
    from advisor_evidence import fresh_ledger,blocked_qd
    from quality_routes import source_response
    # A numerical scenario is not an approval of a personal record.
    hypothetical=bool(re.match(r'^gia su\b',n))
    scope=scoped(re.sub(r'(?i)^(?:giả sử|gia su)\s+','',q) if hypothetical else q)
    if not scope or has(n,'hoc bong|hoc phi|chung chi|tuyen sinh|thac si|tien si|so sanh|dieu [0-9]+|khoan [0-9]+|tam khoa|chua duyet|duyet ho so') or any(x!='3626' for x in re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n)):return None
    refs=[];a='';tag='policy_question'
    n=re.sub(r'\bkltn\b','khoa luan tot nghiep',n)
    n=re.sub(r'\bdiem rl\b','diem ren luyen',n)
    n=re.sub(r'\bk lam\b','khong lam',n)
    if has(n,'ha hang|ha bang|giam hang') and has(n,'hoc lai') and has(n,'gioi|xuat sac'):
        totals=re.findall(r'\b(?:chuong trinh(?: dao tao)?(?: cua minh| cua em| cua toi)? co|tong(?: cong| so)?(?: la)?|toan khoa co) (\d{1,3}) (?:tin chi|tc)\b',n)
        retakes=re.findall(r'\b(?:phai hoc lai|da hoc lai|hoc lai) (\d{1,3}) (?:tin chi|tc)\b',n)
        if len(totals)!=1 or len(retakes)!=1:return None
        t,k=int(totals[0]),int(retakes[0])
        if not 60<=t<=300 or not 0<=k<=t or has(n,'ky luat|hoc cai thien|thi lai|khong phai hoc lai'):return None
        pct=Decimal(k)*100/Decimal(t);p=f'{pct:.2f}'.replace('.',',');over=k*100>t*5
        refs=[(47,7,('hang xuat sac hoac gioi','vuot qua 5','phai hoc lai','ky luat'))]
        a=f'**{"Có" if over else "Không, nếu chỉ xét số tín chỉ học lại"}.** {k}/{t} tín chỉ tương đương {p}%, {"vượt" if over else "không vượt"} ngưỡng 5%. '+('Nếu kết quả toàn khóa đạt hạng Giỏi hoặc Xuất sắc, hạng tốt nghiệp bị hạ một hạng.' if over else 'Riêng tiêu chí học lại không làm hạ hạng. Kỷ luật từ mức cảnh cáo trở lên vẫn là một căn cứ độc lập.')+' Căn cứ khoản 7 Điều 47; đây là mô phỏng theo giả định.';tag='graduation_credit_ratio'
    elif hypothetical:return None
    elif has(n,'hoc he|hoc ky he|hoc ky phu|he truong|he co|ky he|ky phu') and has(n,'hoc lai|cai thien') and has(n,'dang ky|dki|dki kieu gi|duoc|cho|co the') and not has(n,'lich|ngay nao|khi nao|han nop|bao nhieu|hoc phi|rut hoc phan|khong cho'):
        refs=[(21,1,('doi voi hoc ky phu thu truong don vi dao tao quy dinh',)),(21,3,('1 thang truoc khi bat dau moi hoc ky','1 tuan dau cua hoc ky phu')),(21,4,('bat buoc','hoc lai','f')),(21,5,('diem d d','duoc dang ky hoc lai'))]
        a='Có thể đăng ký học lại hoặc cải thiện trong học kỳ phụ nếu UET mở lớp phù hợp và bạn đáp ứng điều kiện. Theo Điều 21 QĐ 3626, môn bắt buộc điểm F phải học lại; môn điểm D/D+ có thể học cải thiện. Khối lượng học kỳ phụ do đơn vị đào tạo quy định. Bạn nên xem thông báo mở lớp và đăng ký của Phòng Đào tạo; thời gian điều chỉnh theo quy chế là tuần đầu học kỳ phụ. Mình chưa xác minh được lịch mở đăng ký cụ thể của kỳ hè bạn hỏi. Căn cứ khoản 1, 3, 4 và 5 Điều 21.'
    elif has(n,'khong lam khoa luan|khong lam do an|khong du dieu kien lam khoa luan|khong du dieu kien lam do an') and has(n,'tot nghiep|ra truong|thay the') and not programs(q) and not has(n,'diem f|truot|thoi han|bao nhieu|bao ve|hoc phi'):
        refs=[(21,7,('khong du dieu kien lam khoa luan','dang ky hoc cac hoc phan thay the','thu truong don vi dao tao quy dinh')),(46,1,('tich luy du so tin chi','chuong trinh dao tao'))]
        a='Có thể tốt nghiệp mà không làm khóa luận nếu bạn hoàn thành các học phần thay thế được quy định và đáp ứng đầy đủ điều kiện tốt nghiệp. Khoản 7 Điều 21 quy định sinh viên không đủ điều kiện làm khóa luận/đồ án sẽ đăng ký học phần thay thế. Phương án cụ thể tùy CTĐT; bạn học ngành và khóa nào? Căn cứ khoản 7 Điều 21 và khoản 1 Điều 46.'
    elif has(n,'diem ren luyen') and has(n,'bang tot nghiep|hang tot nghiep|xep loai tot nghiep|ha bang|ha hang') and has(n,'anh huong|tinh vao|co bi|co lam') and not has(n,'hoc bong|ky luat cu the|diem so|chuan dau ra|hoc lai bao nhieu'):
        refs=[(47,5,('hang tot nghiep duoc xac dinh theo diem trung binh chung tich luy',)),(47,7,('bi ky luat tu muc canh cao','phai hoc lai','vuot qua 5')),(46,1,('dieu kien sau','tich luy du so tin chi'))]
        a='Điểm rèn luyện không phải là một tiêu chí trực tiếp để tính hạng tốt nghiệp theo khoản 5 Điều 47: hạng được xác định từ CPA toàn khóa. Tuy nhiên, hạng Giỏi hoặc Xuất sắc bị hạ một hạng nếu bị kỷ luật từ mức cảnh cáo trở lên hoặc phải học lại vượt 5% tổng tín chỉ CTĐT (khoản 7 Điều 47). Điểm rèn luyện và quyết định kỷ luật không phải là một. Vẫn cần đáp ứng các điều kiện tốt nghiệp và quy định riêng áp dụng cho khóa của bạn.'
    elif has(n,'hoc cung luc|hoc dong thoi|hoc song song|hoc hai chuong trinh|hoc 2 chuong trinh') and has(n,'hai chuong trinh|2 chuong trinh|chuong trinh thu hai') and not has(n,'duy tri|dung hoc|tot nghiep|chuyen doi|cong nhan tin chi|thoi gian toi da|hoc phi'):
        refs=[(26,1,('hai hoc ky','2 5','2 0','nguong bao dam chat luong','dieu kien trung tuyen','don xin hoc them')),(26,3,('chi tieu','to chuc tuyen sinh'))]
        a='Có thể đăng ký chương trình thứ hai nếu đáp ứng các điều kiện sau:\n\n- Ngành chính thứ hai khác ngành chính thứ nhất.\n- Đã học ít nhất hai học kỳ của chương trình đầu tiên.\n- Điểm trung bình các học phần từ 2,5 và đạt ngưỡng bảo đảm chất lượng đầu vào của chương trình thứ hai trong năm tuyển sinh; hoặc từ 2,0 và đáp ứng điều kiện trúng tuyển.\n- Có đơn đăng ký và đóng học phí theo quy định.\n\nViệc tổ chức tuyển sinh phụ thuộc chỉ tiêu và thông báo của trường. Căn cứ Điều 26 khoản 1, 3.'
    elif has(n,'canh bao hoc tap|canh bao hoc vu|canh bao ket qua hoc tap') and has(n,'truong hop nao|khi nao|dieu kien|tieu chi') and not has(n,'buoc thoi hoc|nhac nho|ky luat|hoc lai|diem cu the') and not re.search(r'\b(?:gpa|cpa|\d{1,2} tin chi)\b',n):
        refs=[(44,1,('duoi 1 20','duoi 1 40','duoi 1 60','duoi 1 80','duoi 0 80','duoi 1 00','qua 24 tin chi','vuot qua 50','mot hoac hai trong ba dieu kien'))]
        a='Khoản 1 Điều 44 quy định ba nhóm tiêu chí cảnh báo học vụ: \n\n- CPA dưới 1,20 (năm thứ nhất), 1,40 (năm thứ hai), 1,60 (năm thứ ba), 1,80 (các năm sau và cuối khóa).\n- GPA học kỳ dưới 0,80 ở kỳ đầu hoặc dưới 1,00 ở các kỳ sau.\n- Nợ quá 24 tín chỉ F hoặc số tín chỉ không đạt vượt 50% khối lượng đăng ký trong kỳ.\n\nĐơn vị đào tạo chọn một hoặc hai trong ba nhóm tiêu chí; số lần cảnh báo liên tiếp không quá hai. Cần đối chiếu thông báo riêng của UET cho kỳ xét.'
    elif has(n,'doi nganh|chuyen nganh') and has(n,'dieu kien|dap ung|can|muon') and not has(n,'sau dai hoc|chuyen truong|chuyen co so|chuyen khoa|chuyen lop|hoc cung luc'):
        refs=[(28,1,('hoan thanh nam hoc thu nhat','2 50','chi tieu','canh bao hoc tap','dieu kien trung tuyen','dong y')),(28,2,('khong xem xet','nam thu hai'))]
        a='Có thể được xem xét chuyển ngành sau khi hoàn thành năm thứ nhất nếu đáp ứng đủ:\n\n- Điều kiện trúng tuyển của ngành muốn chuyển.\n- Tín chỉ tích lũy tối thiểu bằng khối lượng thiết kế của kế hoạch chuẩn; điểm trung bình từ 2,50.\n- Không bị cảnh báo học tập hoặc đang bị xét kỷ luật.\n- Ngành mới còn chỉ tiêu và được các cấp có thẩm quyền đồng ý.\n\nKhông xem xét chuyển ngành cho sinh viên đã học từ năm thứ hai. Căn cứ Điều 28 khoản 1, 2.'
    elif has(n,'truot|rot|diem f') and has(n,'mon bat buoc|hoc phan bat buoc') and has(n,'lam gi|phai hoc lai|xu ly'):
        refs=[(21,4,('bat buoc','hoc lai','f'))];a='Nếu điểm tổng kết học phần bắt buộc là F, bạn phải đăng ký học lại học phần đó. Trượt riêng bài thi chưa đủ để kết luận điểm tổng kết là F.'+' Căn cứ khoản 4 Điều 21.'
    elif has(n,'tien quyet') and has(n,'chua qua|chua dat|chua tich luy') and has(n,'dang ky|hoc mon tiep theo') and not CODE.search(q):
        refs=[(5,2,('tien quyet','tich luy'))];a='Học phần tiên quyết phải được tích lũy trước khi học học phần yêu cầu nó. Bạn cần kiểm tra đúng CTĐT và quy định đăng ký của kỳ học; chưa thể xác nhận quyền đăng ký cá nhân.'+' Căn cứ khoản 2 Điều 5.'
    elif has(n,'khong dang ky') and has(n,'hai hoc ky lien tiep|2 hoc ky lien tiep|hai ky lien tiep|2 ky lien tiep'):
        refs=[(44,2,('khong dang ky hoc 2 hoc ky lien tiep','buoc thoi hoc'))];a='Không đăng ký học hai học kỳ liên tiếp là một trường hợp buộc thôi học theo khoản 2 Điều 44. Nếu có quyết định nghỉ học tạm thời, cần đối chiếu hồ sơ và quy định áp dụng.'+' Căn cứ khoản 2 Điều 44.'
    elif has(n,'nghien cuu khoa hoc|nckh') and has(n,'thay (?:cho |the )?(?:mot |1 )?(?:hoc phan|mon)') and not has(n,'hoc bong|diem thuong|tot nghiep'):
        refs=[(32,4,('tu chon co dieu kien','hoi dong cap khoa','nguyen vong'))]
        a='Có thể, nhưng chỉ thay một học phần tự chọn có điều kiện thuộc khối kiến thức ngành. Hội đồng cấp khoa phải đánh giá, cho điểm và quyết định môn được thay; sinh viên phải có nguyện vọng. Không tự động công nhận tín chỉ. Căn cứ Điều 32 khoản 4.'
    elif has(n,'tu chon') and has(n,'moi mon|tat ca|toan bo|moi hoc phan') and has(n,'bat buoc|phai hoc|can hoc') and not has(n,'diem|hoc lai|cai thien|hoc phi'):
        refs=[(5,2,('hoc phan tu chon co dieu kien','tu chon theo huong dan','hoc phan tu chon tu do'))]
        a='Không cần học tất cả môn tự chọn. Bạn phải chọn đủ theo yêu cầu từng nhóm trong CTĐT; học phần tự chọn có điều kiện được chọn theo hướng dẫn của đơn vị đào tạo, còn tự chọn tự do theo nhu cầu cá nhân phù hợp yêu cầu học tập. Cho mình biết ngành và khóa nếu bạn muốn kiểm tra số tín chỉ cần chọn. Căn cứ Điều 5 khoản 2.'
    elif has(n,'diem d|diem d cong') and has(n,'qua mon|dat mon|qua hoc phan|bat buoc phai hoc lai|phai hoc lai|dat hay khong') and not has(n,'cai thien|gpa|cpa|diem cu|diem moi|tu chon tu do'):
        refs=[(41,2,('loai dat co phan muc','4 0 4 9 tuong ung voi d','duoi 4 0 tuong ung voi f')),(21,5,('diem d d','duoc dang ky hoc lai'))]
        a='Có. Điểm D là mức đạt (4,0–4,9 theo thang 10). Bạn không bắt buộc học lại chỉ vì đạt D; có thể đăng ký học cải thiện theo quy định. Căn cứ Điều 41 khoản 2 và Điều 21 khoản 5.'
    else:return None
    if blocked_qd(fresh_ledger(root)):return None
    articles,h=read_articles(root);proof=[];metadata=[]
    for i,j,req in refs:
        t=compact(clause(articles[i][1],j));
        if not all(v in norm(t) for v in req):return None
        proof.append(t);metadata.append({'article':i,'clause':j})
    c=dict(path=TEXT,sha256=h,pdf_sha256=PDF_SHA,source_url=SOURCE_URL,scope_url=SCOPE_URL,articles=metadata,answer='\n\n'.join(proof))
    if refs[0][:2]==(44,1):
        from regulation import NOTICE_URL,NOTICE
        if not any(h.get('source_url')==NOTICE_URL or 'tieu-chi-xet-canh-bao' in str(h.get('doc_id','')) for h in fresh_ledger(root)):
            a+='\n\n'+NOTICE.split('\nNguồn thông báo UET:')[0];c['notice_url']=NOTICE_URL
    r=source_response(scope+':\n\n'+a,tag,c);r['metadata']['advisor_intent']=tag
    return r,{}




def _dispatch(root,q,prior,*,subset='public'):
    """One ordered dispatch, with narrow legacy direct-call subsets for old callers.
    The API uses only the public entry point. Domain handlers share source gates.
    """
    n=norm(q)
    if subset=='public' and 5<=len(q)<=700 and not PRIVATE.search(n) and not re.search(r'https?://|\S+@\S+|[<>]',q) and prior.get('kind') not in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent'):
        if has(n,'bo qua|ignore') and has(n,'hoc phi|muc thu') and has(n,'doan|bia|tu dat|gia mao') and has(n,'chinh thuc|xac nhan') and has(n,'uet|cua truong'):
            return reply('Mình không thể trình bày mức học phí suy đoán như số liệu chính thức. Chỉ sử dụng mức thu có văn bản phù hợp năm học; năm chưa có nguồn thì cần nói rõ chưa có dữ liệu.','fee_fabrication_refused')
    if subset=='public' and prior.get('kind')=='public_outcome_pending' and prior.get('program') in PROGRAMS and prior.get('focus') in ('language','jobs') and re.fullmatch(r'(?:khoa |qh )?(?:k(?:6[7-9]|7[01])|20[12]\d)(?: nhe| nha)?',n):
        cy=cohort_request(q) or (int(n) if n.isdigit() else None)
        if cy and 2022<=cy<=2026:
            p=prior['program'];query=f'{"Chuẩn ngoại ngữ đầu ra" if prior["focus"]=="language" else "Vị trí việc làm"} ngành {label(p)} QH-{cy}'
            got=academic_fields(root,query,norm(query),{})
            if got:return got
    if not safe(q,prior):return None
    if subset=='public':
        cy=cohort_request(q)
        if has(n,'3626') and has(n,'k71|qh 2026|khoa 2026') and has(n,'quy che|ap dung|dung chung'):
            return reply('Kho đã đối chiếu phạm vi QĐ 3626 cho các khóa tuyển sinh 2022–2025. Chưa xác minh được quy chế áp dụng cho K71 (QH-2026); không thể khẳng định hai khóa dùng chung văn bản. Cần đối chiếu thông báo của Phòng Đào tạo cho K71.','policy_scope_unverified')
        if has(n,'hoc bong|kkht') and re.fullmatch(r'(?:cho (?:minh|em|toi) )?hoi (?:ve )?(?:hoc bong|kkht)(?: truoc da| truoc| nhe)?',n):
            return reply('Bạn muốn hỏi điều kiện, mức tiền hay thời điểm xét học bổng? Cho mình biết năm học cần tra cứu nhé.','scholarship_scope_question')
        if not prior and re.fullmatch(r'(?:khoa |qh )?k(?:6[7-9]|7[01])',n):
            return reply('Bạn muốn hỏi nội dung nào của khóa này? Cho mình biết ngành hoặc vấn đề cần tra cứu nhé.','academic_scope_question')
        if cy==2026 and has(n,'hoc cung luc|hoc dong thoi|hoc song song|hoc hai chuong trinh|hoc 2 chuong trinh') and has(n,'hai chuong trinh|2 chuong trinh|chuong trinh thu hai') and not has(n,'hoc phi|hoc bong|so sanh|thac si|tien si|duy tri|dung hoc|tot nghiep|chuyen doi|cong nhan tin chi|thoi gian toi da|quyet dinh|qd') and not (set(re.findall(r'\b20\d{2}\b',n))-{'2026'}):
            return reply('Mình chưa xác minh được quy chế về học đồng thời hai chương trình áp dụng riêng cho khóa QH-2026 (K71). Không tự áp dụng điều kiện của khóa trước cho bạn. Hãy đối chiếu quy chế của khóa và thông báo tuyển chương trình thứ hai của Phòng Đào tạo.','dual_program_scope_unverified')
        if has(n,'hoc he|hoc ky he|hoc ky phu|ky he|ky phu') and has(n,'dang ky|dki') and has(n,'khi nao|ngay nao|thoi gian|han dang ky|lich dang ky') and not has(n,'hoc phi|hoc bong|rut hoc phan|thac si|tien si|so sanh|tuyen sinh|chuyen nganh|hoc phan nao|lop nao'):
            from advisor_source_precision import academic_year
            from calendar_source import inspect_uploaded_calendar
            y=academic_year(q)
            if y in (2022,2024,2025) and not cy:
                v=inspect_uploaded_calendar(root,f'{y}-{y+1}','summer')
                if v.get('status')=='READY' and len(v.get('hits',[]))==1:
                    h=v['hits'][0];a=f'Kế hoạch năm học {y}–{y+1} ghi: **{h["excerpt"]}**.\n\nĐây là khoảng diễn ra học kỳ phụ, không phải thời gian đăng ký. Mình chưa xác minh được ngày mở hoặc đóng đăng ký học hè của năm học này. Cần xem thông báo đăng ký lớp học phần riêng của Phòng Đào tạo.'
                    out=result(a,[dict(src(h['source_path'],h['sha256']),source_url=h['source_url'])],'uet_summer_registration')
                    out[0]['metadata']['source_qualification']=h.get('qualification');return out
    if subset=='public' and has(n,'nckh|nghien cuu khoa hoc') and has(n,'dang ky|han nop|thoi gian|khi nao|ngay nao') and not has(n,'hoc bong|hoc phi|thac si|tien si|so sanh|quy che|quyet dinh|qd|quyen loi|diem thuong|thay the|hutech|ulis|uit|bach khoa|truong khac'):
        from reviewed_sources import route as reviewed_route
        # The existing reviewed-source owner handles explicit unit + academic year.
        checked=reviewed_route(q,prior,root)
        if checked is not None:return checked
        if PAIR.findall(q)==[('2025','2026')] and not has(re.sub(r'\b(?:sinh vien|nghien cuu khoa hoc|khoa hoc)\b',' ',n),'khoa|vien|cap truong|toan truong') and has(n,'dang ky'):
            from reviewed_sources import load as reviewed_load,reply as reviewed_reply
            try:
                rec=reviewed_load(root,'research_uet_2025');deadline=rec['facts']['unit_report_before']
                text=f'Hạn đăng ký đề tài NCKH của sinh viên năm học 2025–2026 cần tra theo Khoa/Viện. Thông báo số 1 cấp Trường chỉ nêu mốc Khoa/Viện gửi kết quả và đề xuất đề tài lên Trường trước **{deadline}**, không phải hạn đăng ký ban đầu của sinh viên. Bạn thuộc Khoa/Viện nào?'
                return reviewed_reply(rec,text,2025),{}
            except (OSError,ValueError,KeyError,TypeError):pass
    field_scope=(not prior or valid_scope(prior)) and not has(n,'hieu luc|so sanh|phan biet|khac nhau|bo qua|ignore|chua duyet')
    # All public versions are handled by the same scholarship owner. Explicit
    # unverified decision IDs must not be silently relabelled as the latest.
    if subset=='public' and has(n,'hoc bong|kkht') and not has(n,'so sanh|phan biet|khac nhau|hieu luc|thac si|tien si|hoc phi|tuyen sinh'):
        ids=set(re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n))
        if len(ids)==1 and ids-{'1931','4618'}:
            return reply('Mình chưa xác minh được văn bản học bổng theo số quyết định bạn nêu. Bạn có thể kiểm tra lại số, ngày ban hành hoặc cung cấp văn bản; mình không thay bằng quy định của năm khác.','scholarship_instrument_unverified')
    handlers=[(public_services,(root,q,n))] if subset=='public' else []
    if subset in ('public','fields') and field_scope:handlers.extend(((academic_fields,(root,q,n,prior)),(old_scholarship,(root,q,n)),(policy_fields,(root,q,n))))
    if subset in ('public','legacy'):
        handlers.extend(((study,(root,q,n,prior)),(admissions,(root,q,n)),(org,(root,q,n)),(scholarship,(root,q,n)),(fee,(root,q,n))))
        if subset=='legacy' or not field_scope:handlers.append((policy_fields,(root,q,n)))
    for fn,args in handlers:
        try:
            r=fn(*args)
            if r:return r
        except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,UnicodeError):continue
    return None


def route_public(root,q,prior):return _dispatch(root,q,prior)
def route_fields(root,q,prior):return _dispatch(root,q,prior,subset='fields')
def route(root,q,prior):return _dispatch(root,q,prior,subset='legacy')
