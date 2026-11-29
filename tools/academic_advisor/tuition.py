"""Pinned source table lookup, not a payment schedule or eligibility determination."""
import hashlib,re
from pathlib import Path
from quality import norm,clean
SOURCES={2024:('Dinh_muc_hoc_phi_dai_hoc_2024.md','3ad05a22390d4729d416bc6a9d84dc2030aae9291e043db4b884ea3a8d0f76b1'),2025:('Quy_dinh_muc_thu_hoc_phi_2025.md','377bdfb1d8c72eb6d23a0489e45edc5809da590bf244fa8e996aa10107eaed1c'),2026:('Quy_dinh_muc_thu_hoc_phi_2026.md','db8d31730c62caa7e9cdedb5ca5462a76696aee0245afd87648f5baceb6e5e32')}

def is_rate_query(q):
    n=norm(q)
    return bool(re.search(r'\bhoc phi\b',n) and re.search(r'\b(?:muc|dinh muc|bao nhieu|so tien|dong|hoc phi)\b',n) and not re.search(r'\b(?:hoc bong|mien|giam|ngoai le|gia han|nop|han dong|dong khi nao|thu tuc|bao luu|so sanh|chenh lech|tang|du kien|du doan|bao nhieu tin chi|tong hoc phi|tinh hoc phi|quoc tich|nuoc ngoai|don vi khac|ngoai chuong trinh|tieng anh|keo dai|bang kep|hutech|tphcm|tp ho chi minh|hoc ky|ca ky|ca khoa)\b',n))

def dimensions(question):
    if not is_rate_query(question):return None
    q=norm(question)
    cy=re.findall(r'(?i)\bQH[- ]*(20\d{2})\b',question)
    if len(cy)!=1:return None
    c=int(cy[0]); t=re.sub(r'(?i)\bQH[- ]*20\d{2}\b','',question)
    ys=re.findall(r'\b(20\d{2})\s*[-–/]\s*(20\d{2})\b',t)
    if ys:
        if len(ys)!=1 or int(ys[0][1])!=int(ys[0][0])+1:return None
        y=int(ys[0][0]); t=re.sub(r'\b20\d{2}\s*[-–/]\s*20\d{2}\b','',t)
        if re.search(r'\b20\d{2}\b',t):return None
    else:
        years=set(map(int,re.findall(r'\b20\d{2}\b',t)))
        if len(years)!=1:return None
        y=years.pop()
    if y not in SOURCES or not 2018<=c<=y:return None
    scopes=[]
    for key,pattern in [('master',r'\b(?:thac si|cao hoc)\b'),('phd',r'\b(?:tien si|nghien cuu sinh)\b'),('standard',r'\b(?:ctdt|chuong trinh(?: dao tao)?|he) chuan\b'),('tt23',r'\b(?:tt\s*23|thong tu 23)\b'),('dm',r'\b(?:dmktkt|dinh muc kinh te ky thuat)\b')]:
        if re.search(pattern,q):scopes.append(key)
    if len(scopes)!=1:return None
    g=scopes[0]
    if g=='standard' and re.search(r'\b(?:clc|chat luong cao)\b',q):return None
    # Standard cohort 2022 requires an explicit source subgroup; no guessing by major abbreviation.
    subgroup=None
    if g=='standard' and c==2022:
        if y==2024:
            # 2024 lists named majors per group, not an unrestricted 'other' group.
            groups=re.findall(r'\bnhom ([123])\b',q)
            if len(groups)==1:
                return y,c,g,{'1':'other','2':'build_space','3':'agri'}[groups[0]]
        sg=[]
        for key,pattern in [('agri',r'\b(?:cong nghe nong nghiep|cnnn)\b'),('build_space',r'\b(?:cong nghe hang khong vu tru|cong nghe xay dung giao thong|cnhkvt|cnktxdgt)\b'),('other',r'\b(?:cac nganh con lai|nganh con lai|cac nganh khac)\b')]:
            if re.search(pattern,q):sg.append(key)
        if len(sg)!=1:return None
        subgroup=sg[0]
        if y==2024 and subgroup=='other':return None
    return y,c,g,subgroup

def read_table(root,y):
    name,pin=SOURCES[y];rel=f'data/raw/uet/markdown/{y}/{name}'
    raw=(Path(root)/rel).read_bytes();text=raw.decode('utf-8-sig').replace('\r\n','\n'); normalized=hashlib.sha256(text.encode()).hexdigest()
    if normalized!=pin:raise ValueError('Tuition source changed; review required: '+rel)
    tables=[];section=None;header=None;rows=[]
    for line in text.splitlines():
        n=norm(line)
        if n.startswith('a cac chuong trinh dao tao bac dai hoc'):section='ug'
        if n.startswith('b cac chuong trinh dao tao bac sau dai hoc'):section='pg'
        if not line.strip().startswith('|'):continue
        cells=[clean(c) for c in line.strip()[1:-1].split('|')]
        if not cells or all(re.fullmatch(r'[-: ]+',c) for c in cells):continue
        if norm(cells[0]) in ('tt','stt'):
            header=cells;rows=[];tables.append((section,header,rows));continue
        if header is not None:rows.append(cells)
    return tables,rel,hashlib.sha256(raw).hexdigest(),normalized

def select_row(tables,y,c,g,sg):
    if y==2024:
        if g=='standard' and c<=2021: ti,ri=0,0
        elif g=='tt23' and c<=2021:ti,ri=1,0 if c==2018 else 1
        elif g=='standard' and c==2022:ti,ri=2,{'agri':2,'build_space':1,'other':0}[sg]
        elif g=='tt23' and c==2022:ti,ri=3,0
        elif g in ('standard','dm') and c in (2023,2024):ti,ri=4,0 if g=='standard' else 1
        else:return None
        if len(tables)<5:raise ValueError('2024 tuition table structure changed')
        _,h,rows=tables[ti];row=rows[ri]
        return h,row
    ug=g in ('standard','tt23','dm')
    section='ug' if ug else 'pg';matches=[(h,r) for s,h,r in tables if s==section]
    if len(matches)!=1:raise ValueError('Unexpected tuition table sections')
    h,rows=matches[0]
    if g=='standard':
        if c<=2021:code='1' if y==2025 else 'I.1'
        elif c==2022:code=('2.' if y==2025 else 'I.2.')+{'agri':'1','build_space':'2','other':'3'}[sg]
        else:code='3' if y==2025 else 'I.3'
    elif g=='tt23':code='II'
    elif g=='dm':code='III'
    elif y==2025:
        # Identical row numbers in two PG subsections; group boundaries matter.
        group='I' if g=='master' else 'II';active=False;rr=[]
        for row in rows:
            if row[0] in ('I','II'):active=row[0]==group;continue
            if active:rr.append(row)
        code='1' if c<=2021 else '2' if c<=2024 else '3';rows=rr
    else:
        # 2026 table has no row for pre-2022 masters. Do not extrapolate.
        if g=='master' and c<=2021:return None
        code=('ThS.'+('1' if c<=2024 else '2')) if g=='master' else ('TS.'+('1' if c<=2021 else '2' if c<=2024 else '3'))
    rr=[r for r in rows if r[0]==code]
    if len(rr)!=1:raise ValueError('Missing/duplicate tuition source row '+code)
    return h,rr[0]

def lookup_tuition(root,question):
    dims=dimensions(question)
    if not dims:return None
    y,c,g,sg=dims;tables,rel,sha,normalized=read_table(root,y);pair=select_row(tables,y,c,g,sg)
    if not pair:return None
    h,row=pair
    if len(h)!=len(row) or len(row)<4:raise ValueError('Tuition column alignment error')
    labels={'standard':'CTĐT chuẩn','tt23':'CLC theo Thông tư 23','dm':'CTĐT theo ĐMKTKT','master':'Thạc sĩ','phd':'Tiến sĩ'}
    lines=[f'Định mức học phí UET – ĐHQGHN năm học {y}-{y+1}, {labels[g]}, khóa QH-{c}:',f'• Phạm vi dòng nguồn: {row[1]}.']
    if y==2024 and g=='standard' and c<=2021:lines.append('• Điều 1: áp dụng chương trình chuẩn/CLC ngành CNTT, các khóa từ 2021 trở về trước.')
    for label,val in zip(h[2:],row[2:]):
        if g in ('standard','tt23','dm') and re.search(r'\b(?:cac don vi dao tao truc thuoc|don vi dao tao khac)\b',norm(label)):continue
        if re.fullmatch(r'\d{1,3}(?:\.\d{3})+',val): lines.append(f'• {label}: {val} đồng.')
        elif val=='-':lines.append(f'• {label}: văn bản không ghi mức.')
        elif val.startswith('Theo Quyết định số'):lines.append(f'• {label}: {val} (cần tra văn bản được dẫn chiếu).')
        else:raise ValueError('Unrecognized tuition amount: '+val)
    if y==2026 and g in ('master','phd') and c>=2025:lines.append('• Ghi chú nguồn: khóa từ QH-2025 còn áp dụng Quyết định 248/QĐ-ĐHCN ngày 10/02/2025.')
    lines.append('Đây là định mức theo đơn vị ghi trong văn bản, không phải lịch thu tiền hay số tiền thực tế phải nộp trong một kỳ.')
    return {'answer':'\n'.join(lines),'year':y,'path':rel,'sha256':sha,'normalized_sha256':normalized,'row_count':1,'table_kind':'tuition_rate'}


def lookup_units(root,year,cohort,example=False):
    """Report source units without claiming the student's program or amount.
    Only the documented QH-2023/2024 rows are supported here. Other cohorts
    continue through the exact row adapter. Never substitute an inferred rate.
    """
    if cohort not in (2023,2024) or year not in SOURCES or cohort>year:return None
    tables,rel,sha,normalized=read_table(root,year)
    pairs=[select_row(tables,year,cohort,g,None) for g in ('standard','dm')]
    if any(not p for p in pairs):return None
    # Read populated cells, not just headers. A dash is not an applicable rate;
    # a separate VNU-unit column is outside ordinary UET undergraduate scope.
    labels=[]
    for h,row in pairs:
        if len(h)!=len(row) or len(h)<4:raise ValueError('Tuition column alignment error')
        if year==2024 and str(cohort) not in row[1]:raise ValueError('Tuition cohort mismatch')
        columns=[]; referenced=False
        for label,value in zip(h[2:],row[2:]):
            if re.search(r'\b(?:cac don vi dao tao truc thuoc|don vi dao tao khac)\b',norm(label)):continue
            if value.strip() in ('','-','–','—'):continue
            if norm(value).startswith('theo quyet dinh'):
                referenced=True;continue
            if not re.fullmatch(r'\d{1,3}(?:\.\d{3})+|\d+',value.strip()):raise ValueError('Unrecognized tuition cell')
            if 'dong' not in norm(label):raise ValueError('Unknown fee unit')
            columns.append(label)
        if not columns:return None
        labels.append((columns,referenced))
    intro=f'Dạ cô, theo bảng định mức năm học {year}-{year+1} đối với khóa QH-{cohort}:'
    if example:intro='Dạ cô, nếu đang hỏi năm nhập học, '+intro.removeprefix('Dạ cô, ')
    lines=[intro]
    if labels[0]==labels[1]:
        lines+=['CTĐT chuẩn/CLC ghi trong bảng và ĐMKTKT:']+['• '+x+'.' for x in labels[0][0]]
        if labels[0][1]:lines.append('Một cột dẫn chiếu quyết định khác; cần đối chiếu văn bản đó.')
    else:
        for title,(columns,referenced) in zip(('CTĐT chuẩn/CLC ghi trong bảng','CTĐT ĐMKTKT'),labels):
            lines.append(title+':');lines+=['• '+x+'.' for x in columns]
            if referenced:lines.append('Một cột dẫn chiếu quyết định khác; cần đối chiếu văn bản đó.')
    lines+=['Chỉ liệt kê đơn vị của ô có mức ghi trong dòng đối chiếu, không phải lịch thu tiền thực tế. Không tự lấy mức của tân sinh viên khóa khác. Muốn xác định số tiền, cần đối chiếu loại chương trình và đúng dòng áp dụng.']
    if example:lines.append('Nếu cô hỏi năm học khác, cần đối chiếu văn bản năm học đó.')
    return {'answer':'\n'.join(lines),'year':year,'path':rel,'sha256':sha,'normalized_sha256':normalized,'row_count':2,'table_kind':'tuition_units'}


PG_SOURCES={2022: ('data/raw/uet/markdown/2022/Dinh_muc_hoc_phi_dao_tao_sau_dai_hoc_2022.md', '52256e967aa1bbb875b8d15766b3dcfdadcbb7473bdde917ab673fe0b4664890'), 2024: ('data/raw/uet/markdown/2024/Dinh_muc_hoc_phi_sau_dai_hoc_2024.md', '6dbcf7c0430833e86a1fa977ec89604db1034c629ccff79e3299e44c238aa640')}
PG_EXTENSION=('data/raw/uet/markdown/2022/Dinh_muc_hoc_phi_dao_tao_sau_dai_hoc_trong_thoi_gian_keo_dai_2022.md', 'c922b8ca5100ff909459705f07083f6b2d25a5aa96c8ed807c70d4062f60aa93')

def postgraduate_rate(root,question):
    """Select the published table by level, intake, academic year and billing unit."""
    from advisor_public_sections import read_source
    from advisor_source_precision import src
    n=norm(question)
    has=lambda pat: bool(re.search(r'\b(?:'+pat+r')\b',n))
    levels=[k for k,pat in [('master','thac si|cao hoc|hoc vien'),('phd','tien si|nghien cuu sinh|ncs')] if has(pat)]
    if not levels or not (has('hoc phi|muc thu') or has('hoc lai|cai thien|keo dai') and has('mat bao nhieu|het bao nhieu|dong|so tien|ton bao nhieu')) or has('hoc bong|nuoc ngoai|quoc tich|mien|giam|le phi|hutech|ulis|uit|bach khoa|truong khac|han nop|han dong|nop khi nao'):return None
    if has('keo dai|qua thoi gian dao tao chuan|qua han dao tao'):
        if set(re.findall(r'\b20\d{2}\b',n)) not in ({'2022'},{'2022','2023'}):return None
        rel,pin=PG_EXTENSION;t,h=read_source(root,rel,pin);nn=norm(t)
        if not all(x in nn for x in ('so tin chi thuc te','50 hoc phi','hoc ky i nam hoc 2022 2023')):return None
        parts=[]
        if 'master' in levels:parts.append('Thạc sĩ: số tín chỉ thực tế đăng ký trong kỳ kéo dài nhân với định mức học phí tín chỉ tương ứng.')
        if 'phd' in levels:parts.append('Tiến sĩ: tính theo niên chế, bằng 50% học phí trong thời gian đào tạo chuẩn của năm học tương ứng.')
        return (('Không, hai bậc có cách tính khác nhau. ' if len(levels)==2 else '')+'Theo quyết định về học phí kéo dài có hiệu lực từ HK I 2022–2023:\n\n'+'\n'.join('- '+x for x in parts)+'\n\nKhông dùng mức của bậc đào tạo khác.',[src(rel,h)])
    if len(levels)!=1 or has('so sanh|chenh lech|ca khoa|hai mon|2 mon|nhieu mon|tong ca|tong cong cac mon'):return None
    level=levels[0]
    pairs=re.findall(r'\b(20\d{2})\s*[-–—/]\s*(20\d{2})\b',question)
    cy=set(map(int,re.findall(r'\b(?:qh|khoa(?: tuyen sinh)?|tuyen(?: sinh)? nam) (20\d{2})\b',n)))
    if len(pairs)!=1 or len(cy)!=1:return None
    y,z=map(int,pairs[0]);c=next(iter(cy))
    if z!=y+1 or c>y or not 2018<=c<=2026 or y not in {*PG_SOURCES,2025,2026}:return None
    # Reject other explicit years, including a different intake/period.
    if set(map(int,re.findall(r'\b20\d{2}\b',n)))-{y,z,c}:return None
    if y in (2025,2026):
        # Do not turn a monthly amount into an annual rate or infer the cross-referenced decision.
        tables,rel,h,canonical=read_table(root,y)
        from advisor_evidence import fresh_ledger
        if any(v.get('content_sha256') in (h,canonical) or rel in (v.get('source_path'),v.get('content_path')) for v in fresh_ledger(root)):return None
        selected=select_row(tables,y,c,level,None)
        if not selected:return None
        header,row=selected
        if len(header)!=5 or len(row)!=5:return None
        repeat=has('hoc lai|cai thien|tu chon')
        if has('mot nam|1 nam|moi nam|theo nam|hang nam|ca nam'):return None
        ix=4 if repeat else 3 if has('tin chi|tc') else 2 if has('mot thang|1 thang|moi thang|theo thang|hang thang') else None
        if ix is None:return None
        unit='tháng' if ix==2 else 'tín chỉ'
        if (ix==2 and 'dong thang' not in norm(header[ix])) or (ix!=2 and 'dong tin chi' not in norm(header[ix])):return None
        if not re.fullmatch(r'\d{1,3}(?:\.\d{3})+',row[ix]):return None
        text=f'{"Thạc sĩ" if level=="master" else "Tiến sĩ"}, khóa tuyển sinh {c}, năm học {y}–{z}: **{row[ix]} đồng/{unit}** ({"học lại, cải thiện, tự chọn tự do" if repeat else "học lần đầu"}).'
        counts=re.findall(r'\b(\d{1,2}) (?:tin chi|tc)\b',n)
        if ix==4 and len(counts)==1 and 1<=int(counts[0])<=30:
            amount=f'{int(row[ix].replace(chr(46),""))*int(counts[0]):,}'.replace(',', '.')
            text+=f' Với {counts[0]} tín chỉ: **{amount} đồng**.'
        if y==2026 and c>=2025:text+=' Bảng ghi chú còn áp dụng QĐ 248/QĐ-ĐHCN ngày 10/02/2025; cần đối chiếu văn bản đó trước khi xác nhận số phải nộp.'
        return text+' Đây là định mức, không phải xác nhận số tiền thực tế phải nộp.',[src(rel,h)]
    rel,pin=PG_SOURCES[y]
    from advisor_evidence import fresh_ledger
    holds=[v for v in fresh_ledger(root) if v.get('content_sha256')==pin]
    if holds:
        # Do not read held rates or present them as a current or historical legal conclusion.
        return ('Bảng định mức học phí sau đại học năm học '+f'{y}–{z}'+' đang được giữ lại để rà soát quan hệ với văn bản điều chỉnh. Mình chưa thể xác nhận mức thu đúng thời điểm bạn hỏi. Cần đối chiếu quyết định gốc và văn bản điều chỉnh.',[])
    t,h=read_source(root,rel,pin)
    plain=[clean(x) for x in t.splitlines()];section=None;header=None;values={}
    for line in plain:
        nn=norm(line)
        if re.match(r'^(?:1|dieu 1) dinh muc hoc phi dao tao thac si',nn):section='master';header=None
        elif re.match(r'^(?:2|dieu 2) dinh muc hoc phi dao tao tien si',nn):section='phd';header=None
        if section!=level or not line.startswith('|'):continue
        cells=[clean(x) for x in line.strip('|').split('|')]
        if norm(cells[0])=='stt':header=cells;continue
        if not header or len(cells)!=len(header) or not cells[0].isdigit():continue
        if y==2022:
            cols=[i for i,x in enumerate(header) if str(c) in x]
            if len(cols)!=1:continue
            unit=norm(cells[1]);key='month' if unit=='1 thang' else 'year' if unit.startswith('1 nam hoc') else 'credit' if unit=='1 tin chi' else None
            if key:values[key]=cells[cols[0]]
        else:
            scope=norm(cells[1]);years=set(map(int,re.findall(r'20\d{2}',scope)))
            if c in years or ('tro ve truoc' in scope and years and c<=min(years)):
                if values:raise ValueError('ambiguous postgraduate tuition rows')
                if 'dong nam' not in norm(header[2]) and 'dong 1 nam' not in norm(header[2]):raise ValueError('annual header')
                if 'tin chi' not in norm(header[3]):raise ValueError('credit header')
                values={'year':cells[2],'credit':cells[3]}
    if not values or any(not re.fullmatch(r'\d{1,3}(?:\.\d{3})+',v) for v in values.values()):return None
    unit='credit' if has('tin chi|tc|hoc lai|cai thien|tu chon') else 'month' if has('mot thang|1 thang|theo thang|moi thang') else 'year' if has('mot nam|1 nam|moi nam|theo nam|hoc lan dau|hang nam') else None
    if unit not in values:return None
    if y==2024 and unit=='credit' and not has('hoc lai|cai thien|tu chon'):return None
    fmt=lambda v:f'{v:,}'.replace(',','.')
    label='Thạc sĩ' if level=='master' else 'Tiến sĩ';u={'credit':'tín chỉ','year':'năm','month':'tháng'}[unit]
    text=f'{label}, khóa tuyển sinh {c}, năm học {y}–{z}: **{values[unit]} đồng/{u}**.'
    if y==2022 and unit=='year':text+=' Một năm học tính 10 tháng.'
    if y==2024:text+=' Mức học lần đầu theo năm; học lại, cải thiện và tự chọn tự do theo tín chỉ.'
    counts=re.findall(r'\b(\d{1,2}) (?:tin chi|tc)\b',n)
    if unit=='credit' and len(counts)==1 and has('hoc lai|cai thien|tu chon|tong|mat bao nhieu') and 1<=int(counts[0])<=30:
        amount=int(values[unit].replace('.',''))*int(counts[0]);text+=f' Với {counts[0]} tín chỉ: **{fmt(amount)} đồng**.'
    return text+' Áp dụng trong thời hạn đào tạo chuẩn, theo định mức đối với người học Việt Nam; không phải xác nhận khoản phải nộp cá nhân.',[src(rel,h)]
