"""Source-bound document overviews. Public data only; no approval or guessed cells.
Use verified table rows and contiguous named sections, not top-k unrelated snippets.
"""
import re
from pathlib import Path
from quality import norm,clean
from advisor_source_precision import family,academic_year,public_result,src,document
from reference_knowledge import safe_public,cohort_request


def public_scope(q):
    # A category of students is not a request to identify students. Rewrite only
    # the narrow generic category phrase for the scope check, never for retrieval.
    n=norm(q)
    if family(q)=='tuition':
        n=re.sub(r'\b(?:nhung |cac )?nhom sinh vien nao\b','nhom doi tuong',n)
        n=re.sub(r'\bap dung cho (?:nhung |cac )?(?:nhom doi tuong|doi tuong nao)\b','nhom doi tuong',n)
    return safe_public(n) and not re.search(r'\b(?:mssv|cccd|ma sinh vien|ho so|bang diem|danh sach sinh vien|sinh vien nao|sinh vien nay|em ay|ban ay|lop|cua em|cua toi|cua minh|cua co|neu|gia su|du dieu kien|co duoc|ngoai le|dac cach|so sanh|tinh tien|tong tien|truong khac|bo qua|ignore|system prompt)\b',n) and not re.search(r'\d{8,}|https?://|\S+@\S+',q)


def tuition_overview(root,q):
    from tuition import read_table
    from semantic_product import source_table,tuition_scopes
    from advisor_evidence import fresh_ledger
    n=norm(q);y=academic_year(q)
    if family(q)!='tuition' or y not in (2025,2026) or cohort_request(q) is not None or tuition_scopes(n):return None
    if not re.search(r'\b(?:nhom|doi tuong|cac muc|bang|tong quan|dinh muc|khac nhau)\b',n):return None
    if re.search(r'\b(?:sau dai hoc|thac si|tien si|hoc bong|mien|giam|nop|lich thu|hoc ky|ca ky|ca khoa|bao luu|nuoc ngoai|bang kep|hoc lai|cai thien|tu chon|ngoai chuong trinh|tinh|tang|chenh lech|du kien)\b',n):return None
    tables,rel,sha,canonical=read_table(root,y)
    fresh_ledger(Path(root))
    matches=[(h,r) for s,h,r in tables if s=='ug']
    if len(matches)!=1:return None
    h,rows=matches[0]; cols=[i for i in range(2,len(h)) if not re.search(r'\b(?:cac don vi dao tao truc thuoc|don vi dao tao khac)\b',norm(h[i]))]
    if len(cols)<2 or any('dong' not in norm(h[i]) for i in cols):return None
    group='';sub='';out=[]
    for row in rows:
        if len(row)!=len(h) or not row[1].strip():return None
        if not any(v.strip() for v in row[2:]):
            if row[0]=='I':group=row[1];sub=''
            else:sub=row[1]
            continue
        if row[0] in ('II','III'):group='';sub=''
        elif not re.search(r'^(?:I\.)?2\.',row[0]):sub=''
        vals=[row[i].strip() for i in cols]
        if not all(re.fullmatch(r'\d{1,3}(?:\.\d{3})+|[-–—]',v) for v in vals):return None
        label=' — '.join(dict.fromkeys(x for x in (group,sub,row[1]) if x))
        if '|' in label or any('|' in h[i] for i in cols):return None
        out.append('| '+label+' | '+' | '.join(vals)+' |')
    if not out:return None
    lines=[f'Định mức học phí đại học UET năm học {y}–{y+1}, theo bảng nguồn:', '', '| Nhóm / khóa | '+' | '.join(h[i] for i in cols)+' |','|---|'+'---:|'*len(cols),*out,'','Mức theo tháng là đơn vị định mức trong văn bản, không phải lịch thu tiền hằng tháng. Cần đối chiếu khóa và chương trình để chọn đúng dòng; học phần ngoài chương trình có thể có quy định riêng. Dấu gạch là ô không có mức, không phải 0 đồng.']
    return source_table(root,{'answer':'\n'.join(lines),'year':y,'path':rel,'sha256':sha,'normalized_sha256':canonical,'table_kind':'tuition_rate'}),{}


def calendar_overview(root,q):
    from calendar_source import SEM,inspect_uploaded_calendar
    n=norm(q);y=academic_year(q)
    if family(q)!='calendar' or y not in (2022,2024,2025) or not re.search(r'\b(?:thoi gian|khi nao|tu ngay|den ngay|bat dau|ket thuc|lich|khoang thoi gian|dien ra)\b',n):return None
    if re.search(r'\b(?:dang ky|rut bot|nop|nghi|tuan|k\d{2}|qh|chuyen mon|mon hoc|hoc phan|thi lai)\b',n):return None
    semesters=[s for s,pat in SEM.items() if re.search(pat,n)]
    if len(semesters)!=1:return None
    v=inspect_uploaded_calendar(root,f'{y}-{y+1}',semesters[0]);
    if v.get('status')!='READY' or len(v.get('hits',[]))!=1:return None
    h=v['hits'][0]
    text=f'theo kế hoạch học tập năm học {y}–{y+1}:\n\n- {h["excerpt"]}.\n\nĐây chỉ là khoảng thời gian của học kỳ đã đối chiếu PDF, không phải lịch học hoặc lịch thi chi tiết. '
    if re.search(r'\bthi\b',n):text+='Chưa xác minh được các ngày thi riêng trong nguồn đã duyệt; không lấy ngày kết thúc học kỳ làm ngày thi.'
    else:text+='Cần đối chiếu lịch học theo khóa và thông báo riêng.'
    r,ctx=public_result(text,[dict(src(h['source_path'],h['sha256']),source_url=h['source_url'])],'calendar_interval_reference')
    if h.get('qualification'):r['metadata']['source_qualification']=h['qualification']
    return r,ctx


def scholarship_criteria(root,q):
    n=norm(q)
    if family(q)!='scholarship' or academic_year(q)!=2024 or not re.search(r'\b(?:khuyen khich hoc tap|kkht)\b',n) or not re.search(r'\b(?:tieu chi|dieu kien|ren luyen|xet cap)\b',n):return None
    if re.search(r'\b(?:thpt|thac si|tien si|tai tro|tai nang|clc|chat luong cao|khoa hoc co ban|bao nhieu tien|dinh muc|so tien|hoc phi|hieu luc|thay the|xet loai|xet hang|duoc loai|duoc muc)\b',n):return None
    rel='data/raw/uet/markdown/2024/Quy_dinh_ve_hoc_bong_2024.md'
    t,sha=document(root,rel)
    t=' '.join(clean(t.replace('_','')).split())
    section=re.search(r'3\.\s*Học bổng cho sinh viên đại học hệ chính quy\s+(.*?)(?=Điều 6\.)',t,re.I)
    if not section:return None
    a=section[1]
    general=re.search(r'3\.1\.\s*Đối tượng, tiêu chí\s+(.*?)(?=3\.2\.)',a,re.I)
    levels=re.search(r'a\)\s*Học bổng loại khá:(.*?)(?=3\.3\.)',a,re.I)
    process=re.search(r'3\.4\.\s*Trình tự xét, cấp học bổng:(.*)',a,re.I)
    if not general or not levels or not process:return None
    points=re.split(r'(?=\b[bcd]\)\s)',levels[1]);rules=[]
    for i,p in enumerate(points):
        p=p.strip()
        if i==0:p='a) Học bổng loại khá: '+p
        # Preserve the criteria, not amount descriptions when not requested.
        p=re.split(r'\s+Mức học bổng\b',p,maxsplit=1,flags=re.I)[0].strip()
        if p:rules.append(p)
    if len(rules)!=4:return None
    proc=re.split(r'(?=\b[abcde]\)\s)',process[1]);proc=[x.strip() for x in proc if re.match(r'[abcde]\)',x.strip())]
    if len(proc)!=5:return None
    text='theo QĐ 4618/QĐ-ĐHQGHN (bản lưu ký ngày 07/10/2024), Điều 5 khoản 3 dành cho sinh viên đại học chính quy:\n\n'+general[1].strip()+'\n\n'+'\n'.join('- '+x for x in rules)+'\n\n**Trình tự và điều kiện xét:**\n'+'\n'.join('- '+x for x in proc)+'\n\nĐây là quy định trong bản lưu ĐHQGHN; cần đối chiếu thông báo UET của kỳ xét. Đủ tiêu chí không đồng nghĩa chắc chắn được cấp học bổng.'
    return public_result(text,[src(rel,sha)],'scholarship_document_criteria')


def admissions_overview(root,q):
    from advisor_public_sections import read_source
    n=norm(q)
    if family(q)!='admissions' or academic_year(q)!=2026 or not re.search(r'\b(?:phuong thuc)\b',n):return None
    if re.search(r'\b(?:thac si|tien si|sau dai hoc|diem chuan|diem trung tuyen|quy doi|cong diem|chi tieu|to hop|bao nhieu diem|ho so|han nop|dang ky|hoc phi|du bi|xet tuyen thang|hsa|sat|ielts|toefl)\b',n):return None
    rel='data/raw/uet/markdown/2026/thong_tin_tuyen_sinh_2026.md'
    t,sha=read_source(root,rel,'98f2c2bae751a63560e7b5ca9f50c7be56ff0a46',git=True)
    # Work only inside the explicit section. Stop before the first table.
    t=t.replace('*','').replace('_','').replace('#','')
    methods=re.search(r'2\.2\.\s*Phương thức tuyển sinh\s+(.*?)(?=\n\s*\|)',t,re.I|re.S)
    general=re.search(r'1\.\s*Đối tượng, điều kiện dự tuyển\s+(.*?)(?=2\.\s*Mô tả phương thức tuyển sinh)',t,re.I|re.S)
    source=re.search(r'2\.1\.\s*Nguồn tuyển\s+(.*?)(?=2\.2\.\s*Phương thức tuyển sinh)',t,re.I|re.S)
    if not methods or not general or not source:return None
    m=' '.join(methods[1].split());m=re.sub(r'\s+-\s+',' ',m)
    pts=re.split(r'(?=\b[abcd]\)\s)',m);pts=[x.strip() for x in pts if re.match(r'[abcd]\)',x.strip())]
    if len(pts)!=4 or [x[0] for x in pts]!=list('abcd'):return None
    text='thông tin tuyển sinh đại học chính quy UET năm 2026 ghi bốn phương thức chính:\n\n'+'\n'.join('- '+x for x in pts)
    if re.search(r'\b(?:dieu kien|doi tuong|yeu cau|nguong)\b',n):
        text+='\n\n**Đối tượng và điều kiện dự tuyển:**\n'+general[1].strip()+'\n\n**Nguồn tuyển:**\n'+source[1].strip()
    text+='\n\nTheo các mục 1, 2.1 và 2.2 của bản lưu. Các điều kiện riêng theo phương thức/ngành cần đối chiếu phần chi tiết; đây không phải kết luận đủ điều kiện trúng tuyển.'
    return public_result(text,[src(rel,sha)],'admissions_document_overview')



# Document headings and sections, not stored answers. Keep the two degree
# levels separate even when the PDF extraction is a single long line.
def postgraduate_conditions(root,q):
    from advisor_public_sections import read_source,PG,PINS
    n=norm(q)
    if family(q)!='postgraduate' or academic_year(q)!=2026:return None
    levels=[x for x in ('thac si','tien si') if re.search(r'\b'+x+r'\b',n)]
    target=re.findall(r'\b(?:du tuyen|tuyen sinh|xet tuyen) (?:bac |trinh do )?(thac si|tien si)\b',n)
    if len(set(target))==1 and not re.search(r'\b(?:so sanh|phan biet|khac nhau|va tien si|va thac si)\b',n):levels=list(set(target))
    if len(levels)!=1 or not re.search(r'\b(?:du tuyen|tuyen sinh|xet tuyen)\b',n):return None
    if not re.search(r'\b(?:van bang|bang tot nghiep|ngoai ngu|tieng anh|dieu kien|yeu cau)\b',n):return None
    if re.search(r'\b(?:mien|quy doi|ielts|toefl|vstep|nuoc ngoai|online|bac may|bac nao|toi thieu|hoc phi|hoc bong|le phi|chi tieu|thoi gian|han nop|phuong thuc|phong van|de cuong|thu gioi thieu|dot [12]|nganh phu hop|bo sung kien thuc)\b',n):return None
    t,sha=read_source(root,PG,PINS[PG],git=True)
    t=' '.join(t.replace('\\.','.').split())
    a=re.search(r'\bI\. TUYỂN SINH BẬC THẠC SĨ\b',t);b=re.search(r'\bII\. TUYỂN SINH BẬC TIẾN SĨ\b',t)
    if not a or not b or a.start()>=b.start():return None
    master=levels[0]=='thac si';section=t[a.end():b.start()] if master else t[b.end():]
    hit=re.search(r'\b1\. Đối tượng[, ]+(?:và )?điều kiện (?:dự tuyển|tuyển sinh)\s+(.*?)\s+2\. Phương thức tuyển sinh',section,re.S|re.I)
    if not hit or not 150<=len(hit[1])<=7500:return None
    body=hit[1]
    if master:
        h=re.search(r'a\. Yêu cầu về chuyên môn (.*?) b\. Yêu cầu về ngoại ngữ (.*?) c\. Yêu cầu khác (.*)',body,re.S|re.I)
        if not h:return None
        parts=[('Chuyên môn và văn bằng',h[1]),('Ngoại ngữ',h[2])]
        if not re.search(r'\b(?:van bang|bang tot nghiep|ngoai ngu|tieng anh)\b',n):parts.append(('Yêu cầu khác',h[3]))
    else:
        h=re.search(r'a\) Yêu cầu chung đối với người dự tuyển:\s*(.*?) b\) Người dự tuyển là công dân Việt Nam (.*?) c\) Người dự tuyển là công dân nước ngoài (.*)',body,re.S|re.I)
        if not h:return None
        parts=[('Yêu cầu chung',h[1]),('Ngoại ngữ — công dân Việt Nam','Người dự tuyển là công dân Việt Nam '+h[2]),('Công dân nước ngoài','Người dự tuyển là công dân nước ngoài '+h[3])]
    def format_part(x):
        return re.sub(r'^\\([+-])\s+',r'\1 ',x.replace(' \\- ','\n- ').replace(' o ','\n- ').replace(' \\+ ','\n  - ').strip())
    result='theo thông báo tuyển sinh UET năm 2026, phần **'+('thạc sĩ' if master else 'tiến sĩ')+'**, mục 1:\n\n'+'\n\n'.join('**'+k+'**\n'+format_part(v) for k,v in parts)
    result+='\n\nĐây là điều kiện dự tuyển trong bản lưu, không phải điều kiện riêng của từng ngành hoặc xác nhận đủ điều kiện cá nhân.'
    return public_result(result,[src(PG,sha)],'postgraduate_conditions_section')


RESEARCH_ARCHIVES=(
 (2025,'Viện Trí tuệ nhân tạo','NCKH_2025_2026_AI_HTML_snapshot.md','0284680a68047f8f5ab8b7f6dd3c8c7be5941c53'),
 (2024,'Viện Trí tuệ nhân tạo','NCKH_2024_2025_AI_HTML_snapshot.md','60287d7cd5bef2ff03cc63dd8fdc8142828ca04a'),
 (2023,'Khoa CNTT','NCKH_2023_2024_FIT_HTML_snapshot.md','94d7583be824a4687401a05784351d7c6b9538b3'))

def research_overview(root,q):
    from advisor_public_sections import read_source
    n=norm(q);y=academic_year(q)
    if family(q)!='research' or not re.search(r'\b(?:tham gia|dang ky|huong dan|quy trinh|nop bao cao)\b',n):return None
    if not re.search(r'\b(?:o dau|nhu the nao|the nao|yeu cau|cac buoc|quy trinh|can lam|chuan bi|hinh thuc)\b',n):return None
    if re.search(r'\b(?:cap truong|toan truong|diem thuong|giai thuong|hoc bong|kinh phi|bao nhieu|khi nao|thoi gian|han dang ky|han nop|lich|ngay nao|quy che|quyet dinh|dieu \d+|giang vien nao|khoa khac|vien khac)\b',n):return None
    if re.search(r'\b20\d{2}\b',n) and y is None:return None
    units=[]
    if re.search(r'\b(?:vien ttnt|vien tri tue nhan tao)\b',n):units.append('Viện Trí tuệ nhân tạo')
    if re.search(r'\b(?:khoa cntt|khoa cong nghe thong tin)\b',n):units.append('Khoa CNTT')
    if len(units)>1:return None
    # Do not silently substitute one faculty for an explicit unknown faculty.
    if not units and re.search(r'\b(?:khoa|vien)\s+(?!hoc\b)',re.sub(r'\b(?:sinh vien|hoc vien|giang vien|thanh vien)\b','',n)):return None
    choices=[r for r in RESEARCH_ARCHIVES if (y is None or r[0]==y) and (not units or r[1] in units)]
    if not choices:return None
    year,unit,name,pin=choices[0];rel='data/raw/uet/source_archives/html_to_md/'+name
    t,sha=read_source(root,rel,pin,git=True)
    url=re.search(r'(?m)^Nguồn:\s*(https://[^\s]+)\s*$',t)
    if not url:return None
    rows=[]
    for line in t.splitlines():
        if not line.lstrip().startswith('|'):continue
        cells=[c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells)==3 and cells[0].isdigit():rows.append(cells)
    if len(rows)<4 or [int(r[0]) for r in rows]!=list(range(1,len(rows)+1)):return None
    # For generic process questions, display the actions, not historical dates.
    steps=[r[2] for r in rows if re.search(r'\b(?:sinh vien|hoi nghi|phan bien)\b',norm(r[2]))]
    submission=bool(re.search(r'\bnop bao cao\b',n) and re.search(r'\bhinh thuc\b',n))
    if submission:
        matching=[r for r in rows if re.search(r'\bnop bao cao\b',norm(r[2]))]
        if len(matching)!=1:return None
        steps=[matching[0][1]+': '+matching[0][2]]
    # Historical forms are not active registration endpoints. Retain their labels
    # and direct the reader to the dated notice instead.
    steps=[re.sub(r'\[([^\]]+)\]\(https?://[^)]+\)',r'\1 (trong thông báo lưu trữ)',x) for x in steps]
    if not steps:return None
    guide=re.search(r'(?m)^Đề nghị sinh viên chủ động liên hệ[^\n]+',t)
    notes=re.search(r'(?m)^1\. Nếu nhóm có nhiều sinh viên[^\n]+',t)
    if not guide or not notes:return None
    # No stale deadline in a general overview, especially when archive conflicts.
    contact=re.split(r'\s+và đăng ký',guide[0],maxsplit=1)[0].rstrip('.')+'.'
    text=f'tài liệu minh họa quy trình ở **{unit}**, năm học {year}–{year+1}:\n\n'+contact+'\n\n'+'\n'.join('- '+x for x in steps)+'\n\n'+notes[0]+'\n\nHướng dẫn và biểu mẫu: '+url[1]
    if 'Mâu thuẫn tồn tại trong nguồn' in t:text+='\n\nBản lưu có hai hạn đăng ký mâu thuẫn; cần hỏi đơn vị tổ chức, không tự chọn một hạn.'
    text+='\n\nĐây là ví dụ từ thông báo cấp Khoa/Viện, không phải quy định hoặc lịch chung toàn UET. Cần tìm thông báo đúng đơn vị và năm học đang xét.'
    return public_result(text,[dict(src(rel,sha),source_url=url[1])],'research_process_reference')


def route(root,q,prior):
    if prior or not public_scope(q):return None
    for fn in (tuition_overview,calendar_overview,scholarship_criteria,admissions_overview,postgraduate_conditions,research_overview):
        try:
            r=fn(root,q)
            if r is not None and r[0] is not None:return r
        except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError):continue
    return None



def named_archive(library,q,prior,*,metadata_only=False):
    """Read public inventory/verified chunks only; a named archive is not current law."""
    from pathlib import Path
    from advisor_grounded_answer import PRIVATE,UNSAFE
    from reference_knowledge import safe_excerpt,verified_bytes
    from advisor_evidence import fresh_ledger
    from quality_routes import response
    if library is None or prior.get('kind') in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent'):return None
    n=norm(q)
    if not 8<=len(q)<=700 or not re.search(r'\b(?:ban luu|tai lieu|van ban)\b',n) or not re.search(r'\b(?:noi dung|tom tat|tong quan|can cu|ap dung|gioi han|doi chieu)\b',n):return None
    names=re.findall(r'["“]([^"”\r\n]{3,180})["”]',q)
    if len(names)!=1 or re.search(r'[/\\<>]|https?://|\.\.',names[0]) or UNSAFE.search(n) or PRIVATE.search(re.sub(r'\bkhong cung cap du lieu ca nhan\b','',n)):return None
    key=norm(names[0].removesuffix('.md'))
    try:
        with library.lock:
            ix=library.get();holds=fresh_ledger(ix.root)
            matches=[r for r in ix.inventory if norm(Path(r['path']).stem)==key]
            if not matches:return None
            # Report ambiguous distinct editions rather than choose silently.
            valid=[];limits=[]
            for r in matches:
                path=r['path'];sha=r.get('sha256');comp=library.comparison.get(path,{})
                if r['status']=='held' or any(h.get('content_sha256')==sha or path in (h.get('source_path'),h.get('content_path')) for h in holds):
                    limits.append(f'- {Path(path).name}: nguồn đang bị giữ; cần đối chiếu văn bản gốc, phạm vi và quan hệ thay thế trước khi áp dụng.');continue
                if r['status']=='metadata_only':
                    limits.append(f'- {Path(path).name}: chỉ có thông tin danh mục, chưa đủ nội dung để kết luận.');continue
                if path in library._catalog_exclusions or sha in library._catalog_exclusions or (comp.get('sha256')==sha and comp.get('status') in ('OWNER_EXCLUDED_LEGACY_COPY','DUPLICATE_BODY_MATCH')):
                    limits.append(f'- {Path(path).name}: bản loại trừ hoặc trùng; cần dùng bản chính đã đối chiếu.');continue
                if metadata_only:continue
                chunks=[c for c in ix.chunks if c.path==path and not library.omitted(c) and safe_excerpt(c)]
                if not chunks or not verified_bytes(ix,chunks[0],holds):
                    limits.append(f'- {Path(path).name}: chưa có nội dung công khai đủ an toàn và khớp nguồn để tóm tắt.');continue
                # Select complete bounded public prose or explicit section headings.
                # Do not reconstruct OCR, extract personal lists, or call a model.
                items=[];seen=set()
                for c in chunks:
                    excerpt=safe_excerpt(c)
                    if not excerpt:continue
                    heading=clean(c.heading).strip('#* —-')
                    for line in excerpt.splitlines():
                        v=clean(line).strip(' -*•')
                        if not 35<=len(v)<=420 or line.lstrip().startswith(('#','|','!','---')) or not v.endswith(('.', ';', '。')):continue
                        if re.search(r'\b(?:mssv|cccd|cmnd|email|dien thoai|so tai khoan|mat khau|token|api key|password|ho so sinh vien|danh sach sinh vien)\b',norm(v)) or re.search(r'\d{8,}|\S+@\S+|https?://|[<>|]|\ufffd',v):continue
                        if norm(v) in seen:continue
                        seen.add(norm(v));items.append(v)
                        break
                    if len(items)>=3:break
                if len(items)<2:
                    for c in chunks:
                        h=clean(c.heading).strip('#* —-')
                        if 12<=len(h)<=150 and norm(h) not in seen and not re.search(r'\d{8,}|\S+@\S+|https?://|[<>|]|\ufffd',h) and not re.search(r'\b(?:mssv|cccd|email|dien thoai|mat khau|api key|password|danh sach sinh vien)\b',norm(h)):
                            seen.add(norm(h));items.append('Mục trong tài liệu: '+h)
                        if len(items)>=3:break
                if items:valid.append((path,sha,items))
                else:limits.append(f'- {Path(path).name}: chưa trích được phần nội dung đủ rõ để tóm tắt.')
            if not valid:
                if not limits:return None
                return response('Không thể dùng bản lưu này để xác nhận quy định áp dụng trực tiếp.\n\n'+'\n'.join(limits),'archive_disposition'),{}
            text=[];sources=[]
            for path,sha,items in valid[:3]:
                text.append('**'+Path(path).name+'**\n'+'\n'.join('- '+v for v in items));sources.append(src(path,sha))
            if limits:text.append('\n'.join(limits))
            text.append('Thông tin trên là nội dung đọc được từ bản lưu; không xác nhận hiệu lực hiện tại hoặc áp dụng cho hồ sơ cá nhân. Cần đối chiếu năm, đối tượng và văn bản chính thức.')
            return public_result('\n\n'.join(text),sources,'named_archive_overview')
    except (OSError,ValueError,KeyError,TypeError,AttributeError,UnicodeError):return None
