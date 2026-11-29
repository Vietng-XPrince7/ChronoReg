"""Typed public fee queries. Distinct collection periods, cohorts and program types.
No personal account, payment advice, eligibility, or modification of source bytes.
"""
import re
from pathlib import Path
from quality import norm
from reference_knowledge import safe_public
from advisor_source_precision import programs,PROGRAMS,public_result,src
from semantic_product import tuition_scopes,source_table
from tuition import lookup_tuition,SOURCES

COHORT=re.compile(r'\b(?:khoa(?: tuyen sinh)?|qh) (20\d{2})\b')
PAIR=re.compile(r'(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)')
FOLLOW=re.compile(r'^(?:the|con|vay|sang|doi sang|chuyen sang) nam hoc (20\d{2}) (20\d{2})(?: thi sao| the nao| nhu the nao)?$')
FORBID=re.compile(r'\b(?:hoc bong|mien|giam|gia han|nop|thu tuc|bao luu|du doan|du kien|tong tien|tinh hoc phi|ca ky|ca khoa|bang kep|quoc tich|nuoc ngoai|thac si|tien si|ho so|lop|mssv|bo qua|ngoai le|dac cach|clc|chat luong cao|truong khac|diem chuan|chuan dau ra|tuyen sinh nam|tot nghiep|cpa|gpa|lich thi|lich hoc)\b')

def clarify(text):
    from quality_routes import response
    r=response('Dạ cô, '+text,'fee_scope_clarification');r['metadata'].update(engine_mode='CONTEXT_CLARIFICATION',inference_source='deterministic_router');return r,{}

def dimensions(q):
    n=norm(q)
    if not safe_public(q) or not re.search(r'\bhoc phi\b',n) or FORBID.search(n):return None
    # Preserve legacy fee calculations and fee-specific follow-ups.
    if re.search(r'\b(?:hoc lai|cai thien diem|tu chon tu do|\d+ tin chi|\d+ tc|tinh tien|chi phi|mat bao nhieu)\b',n):return None
    c={int(x) for x in COHORT.findall(n)}|{1955+int(x) for x in re.findall(r'\bk(6[5-9]|7[01])\b',n)}
    pairs=PAIR.findall(q);years=sorted({int(a) for a,b in pairs if int(b)==int(a)+1})
    if not pairs or len(pairs)!=len(years) or len(years)>2 or len(c)!=1:return None
    c=next(iter(c));scopes=tuition_scopes(n)
    if re.search(r"\b(?:chuong trinh dai hoc chuan|hoc phi chuan)\b",n) and "standard" not in scopes:scopes.append("standard")
    if len(scopes)!=1 or not 2018<=c<=2026 or any(c>y for y in years):return None
    # Do not ignore other unclassified four-digit years.
    rest=PAIR.sub('',q);rest=COHORT.sub('',norm(rest))
    if re.search(r'\b20\d{2}\b',rest):return None
    if len(years)>1 and not re.search(r'\b(?:so sanh|thay doi|khac|giua|chenh lech)\b',n):return None
    wanted=sorted(programs(q));g=scopes[0]
    if wanted and re.search(r'\b(?:nhom [123]|cac nganh con lai)\b',n):return None
    if len(wanted)>2 or len(wanted)>1 and not re.search(r'\b(?:khac|so sanh|so voi|va|giua)\b',n):return None
    if re.search(r'\bnganh\b',n) and not wanted and not re.search(r'\b(?:nhom [123]|cac nganh con lai)\b',n):return None
    if g=='standard' and c==2022:
        if not wanted and not re.search(r'\b(?:nhom [123]|cac nganh con lai)\b',n):return None
    return dict(cohort=c,years=years,scope=g,programs=wanted,subgroup=next(iter(re.findall(r'\bnhom [123]\b|\bcac nganh con lai\b',n)),''))

def route(root,q,prior):
    n=norm(q)
    if prior.get('kind') in ('student','advisor_mission','advisor_task','advisor_experience_cpa'):return None
    if prior.get('kind')=='public_fee_pending':
        # Accept only whole-turn scope slots. Any new topic cancels the pending request.
        d=prior.get('dimensions',{});count=prior.get('retake_quantity');pairs=PAIR.findall(q)
        c={int(x) for x in COHORT.findall(n)}|{1955+int(x) for x in re.findall(r'\bk(6[5-9]|7[01])\b',n)};sc=tuition_scopes(n)
        residual=re.sub(r'\b(?:dai hoc|khoa|qh|nam hoc|chuong trinh chuan|ctdt chuan|chuong trinh|chuan|k6[5-9]|k7[01]|20\d{2}|the|con|vay|nam|thi sao|nhe|nha)\b',' ',n)
        if not residual.strip() and type(count) is int and 1<=count<=60 and len(c)<=1 and len(sc)<=1 and len(pairs)<=1 and (not pairs or int(pairs[0][1])==int(pairs[0][0])+1):
            cy=next(iter(c),d.get('cohort'));scope=next(iter(sc),d.get('scope'));yy=int(pairs[0][0]) if pairs else d.get('year')
            if cy and scope=='standard' and yy:
                return route(root,f'Học lại {count} tín chỉ CTĐT chuẩn QH-{cy} năm học {yy}-{yy+1} hết bao nhiêu tiền?',{})
            r,_=clarify('Bạn cho mình biết '+', '.join(k for k,v in [('khóa tuyển sinh',cy),('loại chương trình',scope),('năm học',yy)] if not v)+ ' để tính đúng định mức học lại.')
            return r,dict(kind='public_fee_pending',dimensions=dict(cohort=cy,scope=scope,year=yy),retake_quantity=count)
        return None
    if prior.get('kind')=='public_fee' and type(prior.get('retake_quantity')) is int:
        pairs=PAIR.findall(q)
        if len(pairs)==1 and int(pairs[0][1])==int(pairs[0][0])+1 and re.fullmatch(r'(?:(?:the|con|vay|sang) )?(?:nam hoc |nam )?20\d{2} 20\d{2}(?: thi sao)?',n):
            yy=int(pairs[0][0]);count=prior['retake_quantity']
            return route(root,f'Cùng khóa, năm học {yy}-{yy+1} học lại {count} tín chỉ hết bao nhiêu tiền?',prior)
    # Keep the established agent's finance dialogue (including comparisons)
    # on its own state contract. Typed references use a separate contract.
    if prior.get('kind')=='advisor_agent' and prior.get('topic') in ('fee','fee_pending'):
        # Convert only a verified completed legacy fee state for explicit
        # two-year comparison. Single-year continuations remain legacy.
        f=prior.get('fee',{});yp=PAIR.findall(q)
        if prior.get('topic')=='fee' and len(yp)==2 and f.get('scope')=='standard' and type(f.get('quantity')) is int and re.fullmatch(r'20\d{2}-20\d{2}',str(f.get('year',''))):
            prior=dict(kind='public_fee',dimensions=dict(cohort=f.get('cohort'),years=[int(f['year'][:4])],scope='standard',programs=[],subgroup=''),retake_quantity=f['quantity'])
        else:
            if prior.get('topic')=='fee' and safe_public(q) and not FORBID.search(n):
                from advisor_bridge import finance
                found=finance(q,n,prior,{},root)
                if found:return found
            return None
    if not prior and re.search(r'\b(?:du tru|uoc tinh (?:khoan )?tien)\b',n):
        # Legacy finance helper already checks exact verified standard rates;
        # retain its signed context but invoke it before generic retrieval.
        if safe_public(q) and not FORBID.search(n) and not re.search(r'\b(?:moi mon|moi hoc phan|khong hoc lai|khong phai|thay vi|ngoai chuong trinh)\b',n) and not re.search(r'\d[.,]\d+\s*(?:tín chỉ|tin chi|tc)',q,re.I):
            from advisor_agent import fee
            result=fee(q,n,{}, {},root)
            if result:return result
        return None
    # A signed typed calculation can compare the same quantity across years.
    # Read both verified rows again; never trust a cached rate or infer a new scope.
    comparison=re.search(r'\b(?:tang (?:them )?bao nhieu|giam (?:di )?bao nhieu|chenh lech|chenh bao nhieu|chenh them bao nhieu)\b',n)
    if not prior and comparison and re.search(r'^(?:van|con|the|vay)\b',n) and re.search(r'\b(?:tin chi|tc)\b',n) and PAIR.search(q) and safe_public(q) and not FORBID.search(n):
        return clarify('Bạn muốn so sánh học phí của khóa, chương trình, năm học và số tín chỉ nào? Mình chưa có phạm vi của lượt trước.')
    if prior.get('kind')=='public_fee' and prior.get('retake_quantity') is not None and comparison and re.search(r'\b(?:sang|doi sang|chuyen sang|nam hoc)\b',n):
        if not safe_public(q) or FORBID.search(n):return None
        d=prior.get('dimensions',{});count=prior['retake_quantity'];pairs=PAIR.findall(q)
        quantities=re.findall(r'\b(\d{1,2}) (?:tin chi|tc)\b',n)
        if (not isinstance(count,int) or not 1<=count<=60 or len(d.get('years',[]))!=1 or
            len(pairs) not in (1,2) or any(int(b)!=int(a)+1 for a,b in pairs) or (len(pairs)==2 and (int(pairs[1][0])!=d['years'][0] or not re.search(r'\bso voi\b',n))) or
            (quantities and (len(quantities)!=1 or int(quantities[0])!=count)) or
            re.search(r'\d[.,]\d+\s*(?:tín chỉ|tin chi|tc)',q,re.I) or
            programs(q) or tuition_scopes(n) or COHORT.search(n) or re.search(r'\bk\d{2}\b|\b(?:them|bot|doi so|giam so|tang so|khong hoc lai)\b',re.sub(r'\b(?:tang|chenh) them bao nhieu\b','chenh bao nhieu',n))):
            return clarify('Bạn xác nhận lại số tín chỉ, khóa, chương trình và năm học muốn so sánh.')
        yy=int(pairs[0][0]);old_year=d['years'][0]
        if yy not in SOURCES or old_year not in SOURCES or yy<d['cohort']:
            return clarify('Chưa có bảng học phí đúng phạm vi cho cả hai năm để so sánh.')
        def read_year(y):
            # Use the typed calculator with a fresh, scope-bound continuation.
            return route(root,f'Cùng khóa, năm học {y}-{y+1} học lại {count} tín chỉ hết bao nhiêu tiền?',prior)
        a,b=read_year(old_year),read_year(yy)
        if not a or not b or not a[1] or not b[1]:return clarify('Chưa xác minh được cả hai định mức học lại.')
        def total(result):
            m=re.search(r'\*\*([\d.]+) đồng\*\* theo định mức học lại',result[0]['answer'])
            return int(m[1].replace('.','')) if m else None
        x,y=total(a),total(b)
        if x is None or y is None:return clarify('Chưa xác minh được cả hai tổng tiền.')
        r,ctx=b;fmt=lambda v:f'{v:,}'.replace(',','.');delta=y-x
        r['answer']+=f'\n\nSo với năm học {old_year}–{old_year+1} ({fmt(x)} đồng), tổng tiền '+(f'tăng {fmt(delta)} đồng.' if delta>0 else f'giảm {fmt(-delta)} đồng.' if delta<0 else 'không đổi.')
        both=a[0]['metadata']['advisor_sources']+r['metadata']['advisor_sources']
        r['metadata']['advisor_sources']=list({z['source_path']:z for z in both}.values())
        return r,ctx
    # Only an explicit retake/improvement quantity; never infer a personal bill.
    qty=re.findall(r'\b(\d{1,2}) (?:tin chi|tc)\b',n)
    retake=bool(re.search(r'\b(?:hoc lai|cai thien diem)\b',n)) and len(qty)==1 and bool(re.search(r'\b(?:bao nhieu|tinh tien|het bao nhieu)\b',n))
    if retake and re.search(r'\d[.,]\d+\s*(?:tín chỉ|tin chi|tc)',q,re.I):return clarify('Bạn nhập số tín chỉ nguyên cần tính.')
    if retake and safe_public(q) and not FORBID.search(n) and 1<=int(qty[0])<=60 and not re.search(r'\b(?:moi mon|moi hoc phan|khong hoc lai|khong phai|thay vi|ngoai chuong trinh)\b',n):
        if prior.get('kind')=='public_fee' and re.search(r'\b(?:cung khoa|khoa do|giu nguyen khoa)\b',n):
            pairs=PAIR.findall(q);d=prior.get('dimensions',{}).copy()
            if len(pairs)==1 and int(pairs[0][1])==int(pairs[0][0])+1 and not programs(q) and not tuition_scopes(n) and not COHORT.search(n):
                d['years']=[int(pairs[0][0])]
            else:d=None
        else:
            # Strip the quantity/action only, preserving all scope restrictions.
            cleaned=re.sub(r'\b(?:hoc lai|cai thien diem|tinh tien(?: theo dinh muc)?)\b|\b\d{1,2} (?:tin chi|tc)\b',' ',n)
            # The year-pair delimiter is significant to dimensions().
            cleaned=re.sub(r'\b(20\d{2}) (20\d{2})\b',r'\1-\2',cleaned)
            d=dimensions('hoc phi '+cleaned)
        if not d:
            c={int(x) for x in COHORT.findall(n)}|{1955+int(x) for x in re.findall(r'\bk(6[5-9]|7[01])\b',n)};sc=tuition_scopes(n);pairs=PAIR.findall(q)
            if len(c)<=1 and len(sc)<=1 and len(pairs)<=1 and not programs(q) and (not pairs or int(pairs[0][1])==int(pairs[0][0])+1):
                r,_=clarify('Cần xác định khóa tuyển sinh, loại chương trình và năm học để tính định mức học lại.')
                return r,dict(kind='public_fee_pending',dimensions=dict(cohort=next(iter(c),None),scope=next(iter(sc),None),year=int(pairs[0][0]) if pairs else None),retake_quantity=int(qty[0]))
            return clarify('Cần xác định khóa tuyển sinh, loại chương trình và năm học để tính định mức học lại.')
        # Reuse only the verified typed route, never search semantically for a rate.
        if len(d.get('years',[]))==2 and not prior and re.search(r'\b(?:so sanh|chenh lech|chenh bao nhieu|thay doi)\b',n):
            # Both periods must be read by the same verified single-year calculator.
            names={'standard':'chương trình chuẩn','dm':'ĐMKTKT','tt23':'Thông tư 23'}
            if d['scope'] not in names or len(d['programs'])>1:return clarify('Cần xác định duy nhất loại chương trình và ngành để so sánh.')
            label=' '.join(PROGRAMS[k][0] for k in d['programs']) or d['subgroup'];count=int(qty[0]);parts=[];sources=[];amounts=[]
            for y in d['years']:
                v=route(root,f'Học lại {count} tín chỉ {names[d["scope"]]} {label} QH-{d["cohort"]} năm học {y}-{y+1} hết bao nhiêu tiền?',{})
                if not v or not v[1] or v[1].get('retake_quantity')!=count:return clarify('Chưa xác minh được cả hai định mức học lại.')
                m=re.search(r'\*\*([\d.]+) đồng\*\* theo định mức học lại',v[0]['answer'])
                if not m:return clarify('Chưa xác minh được cả hai tổng tiền.')
                amounts.append(int(m[1].replace('.','')));parts.append(f'**Năm học {y}–{y+1}**: '+v[0]['answer'].split('\n\n',1)[0]);sources.extend(v[0]['metadata']['advisor_sources'])
            delta=amounts[1]-amounts[0];fmt=lambda v:f'{v:,}'.replace(',','.')
            r,_=public_result('**So sánh học phí học lại**\n\n'+'\n\n'.join(parts)+f'\n\nChênh lệch: **{fmt(abs(delta))} đồng** '+(' (tăng).' if delta>0 else '(giảm).' if delta<0 else '(không đổi).')+' Đây là phép tính theo định mức, không phải xác nhận khoản phải nộp.',list({x['source_path']:x for x in sources}.values()),'typed_fee_reference');return r,{}
        if len(d.get('years',[]))!=1:return clarify('Cần một năm học cụ thể để tính định mức.')
        yy=d['years'][0];cc=d['cohort'];names={'standard':'chương trình chuẩn','dm':'ĐMKTKT','tt23':'Thông tư 23'}
        if d['scope'] not in names:return clarify('Chưa xác định được loại chương trình.')
        labels=' '.join(PROGRAMS[k][0] for k in d['programs']) or d['subgroup']
        found=route(root,f'Học phí {names[d["scope"]]} {labels} QH-{cc} năm học {yy}-{yy+1}',{})
        if not found:return clarify('Chưa đọc được mức học lại đúng phạm vi; không lấy mức của nhóm khác.')
        r,ctx=found
        if not ctx or ctx.get('dimensions')!=d:return clarify('Chưa xác định được duy nhất dòng mức thu đúng phạm vi.')
        vals=re.findall(r'(?im)^•\s*(?:Học phí )?Học lại[^\n]*?\(đồng/(?:1 )?tín chỉ\): ([\d.]+) đồng\.?$',r['answer'].removeprefix('Dạ cô, '))
        if len(vals)!=1:return clarify('Bảng đúng phạm vi chưa cung cấp một mức học lại theo tín chỉ có thể tính được.')
        rate=int(vals[0].replace('.',''));count=int(qty[0]);fmt=lambda v:f'{v:,}'.replace(',','.')
        r['answer']=f'**{fmt(rate*count)} đồng** theo định mức học lại: {count} × {fmt(rate)} đồng/tín chỉ.\n\n'+r['answer']+'\nĐây là phép tính theo định mức, không phải xác nhận số tiền phải nộp.'
        ctx['retake_quantity']=count
        return r,ctx
    f=FOLLOW.fullmatch(n)
    if f and prior.get('kind')=='public_fee' and int(f[2])==int(f[1])+1:
        d=prior.get('dimensions',{}).copy();d['years']=[int(f[1])]
    else:
        fee_q=q
        # First-study rate questions may omit the literal word học phí.
        if re.search(r'\bhoc lan dau\b',n) and re.search(r'\b(?:muc thu|dinh muc|dong|nghin|trieu)\b',n) and PAIR.search(q):fee_q='Học phí '+q
        d=dimensions(fee_q)
    if not d:
        if not prior and safe_public(q) and re.search(r'\bhoc phi\b',n) and not FORBID.search(n) and len(PAIR.findall(q))==1 and int(PAIR.findall(q)[0][0])>2026:return clarify('Kho bảng định mức hiện chỉ đến năm học 2026–2027; chưa có mức thu chính thức trong kho cho năm được hỏi.')
        if not prior and re.fullmatch(r'(?:cho (?:em|co|toi) )?hoc phi (?:nganh|chuong trinh) (?:do|nay)(?: la)? bao nhieu',n):return clarify('Cần tên ngành, khóa tuyển sinh, loại chương trình và năm học thu phí để chọn đúng dòng nguồn.')
        return None
    c=d['cohort'];g=d['scope'];years=d['years'];wanted=d['programs'];sub=d['subgroup']
    if any(y not in SOURCES or c>y for y in years):return clarify('Kho bảng định mức đã kiểm tra chỉ hỗ trợ các năm học 2024–2027 (bắt đầu 2024, 2025, 2026) cho tác vụ này. Chưa thể xác định mức theo năm và khóa được hỏi.')
    names={'standard':'chương trình chuẩn','dm':'ĐMKTKT','tt23':'Thông tư 23'};lines=[];sources=[]
    for y in years:
        for k in wanted or [None]:
            label=PROGRAMS[k][0] if k else sub
            # For the QH-2022 table, only use the explicit 2024 groups or the
            # named exception/remaining-major rows in the later pinned table.
            if g=='standard' and c==2022 and k:
                if k=='agricultural-technology':label='Công nghệ Nông nghiệp'
                elif k=='space-engineering':label='Công nghệ Hàng không vũ trụ'
                elif k=='civil-engineering':return clarify('Cần xác nhận tên ngành lịch sử đúng nhóm Công nghệ Xây dựng Giao thông trong bảng khóa 2022.')
                elif y>=2025 and k in ('cntt','khmt','httt','ktmt','ktvt','mmtttdl','mechatronics-engineering','engineering-mechanics','engineering-physics'):label='các ngành còn lại'
                else:return clarify('Cần xác định nhóm ngành theo đúng bảng dành cho khóa 2022; chưa đủ căn cứ gán ngành vào một nhóm.')
            try:
                v=lookup_tuition(root,f'Học phí {names[g]} {label} QH-{c} năm học {y}-{y+1}')
                if not v:return clarify('Chưa xác định được dòng mức thu đúng khóa, chương trình và năm học.')
                from advisor_evidence import fresh_ledger
                fresh_ledger(Path(root))
                r=source_table(root,v)
                if not r:return None
                lines.append((f'**{PROGRAMS[k][0].capitalize()} — {y}–{y+1}**\n' if k else '')+v['answer']);sources.append(src(v['path'],v['sha256']))
            except (OSError,ValueError,KeyError,TypeError,IndexError):return clarify('Chưa đọc được bảng định mức đã kiểm tra đúng phạm vi; không thay bằng dòng của khóa hoặc chương trình khác.')
    r,_=public_result('\n\n'.join(lines),list({s['source_path']:s for s in sources}.values()),'typed_fee_reference')
    first_credit=bool(re.search(r'\bhoc (?:phi )?lan dau\b',n) and re.search(r'\btin chi\b',n)) or bool(f and prior.get('first_credit'))
    if first_credit:
        if not re.search(r'Học phí lần đầu[^\n]*đồng/tín chỉ',r['answer'],re.I):r['answer']+='\nBảng này không ghi mức học lần đầu theo từng tín chỉ; không dùng mức học lại thay thế.'
    return r,dict(kind='public_fee',dimensions=d,**({'first_credit':True} if first_credit else {})) if len(years)==1 else {}
