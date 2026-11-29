"""Read annual KKHT rate tables, never infer missing rates or eligibility.

Supported sources: 2023-24 and 2025-26 published rate tables in main.
The 2026 eligibility decision is not a rate table. No extrapolation.
"""
from pathlib import Path
import hashlib,re
from quality import clean,norm

SOURCES={
 2023:('Dinh_muc_hoc_bong_kkht_2023.md',9,'3f810dc0ac46bfccaa177a75cd2850aa5887fa49b0b56bad56f7b8b538bb3922'),
 2025:('Quy_dinh_muc_hoc_bong_2025.md',8,'46c665cb743b7723af594dd780fdad7b1b90004a8737f4f3f50734e1311fe26b'),
}
GRADES={'xuat sac':'Xuất sắc','gioi':'Giỏi','kha':'Khá'}
GROUPS={'standard':'Chương trình chuẩn','clc_cntt':'Lớp CLC ngành CNTT','tt23':'CLC theo TT23','combined':'CLC theo TT23 hoặc định mức kinh tế kỹ thuật','dmktkt':'Định mức kinh tế kỹ thuật'}

def group_of(s):
    n=norm(s)
    tt=bool(re.search(r'\b(?:tt\s*23|thong tu 23)\b',n))
    dm=bool(re.search(r'\b(?:dmktkt|dinh muc kinh te ky thuat)\b',n))
    if tt and dm:return 'combined'
    if tt:return 'tt23'
    if dm:return 'dmktkt'
    if re.search(r'\b(?:clc|chat luong cao)\b',n) and re.search(r'\b(?:cntt|cong nghe thong tin)\b',n):return 'clc_cntt'
    if re.search(r'\bchuan\b',n):return 'standard'
    return None

def subgroup(s):
    n=norm(s)
    if re.search(r'\b(?:cnnn|cong nghe nong nghiep)\b',n):return 'agri'
    if re.search(r'\b(?:xdgt|cnktxd|cnkhkvt|cnhkvt|hkvt|xay dung|hang khong vu tru)\b',n):return 'build_space'
    if re.search(r'\b(?:cac nganh khac|cac nganh con lai|nganh khac|nganh con lai)\b',n):return 'other'
    return None

def cohorts(s):
    """Return years explicitly covered by a source row or question."""
    n=norm(s); m=re.search(r'\bqh (20\d{2})',n)
    if not m:return set()
    start=int(m[1]);tail=n[m.end():]
    if tail.startswith(' tro ve truoc'):return set(range(1900,start+1))
    r=re.match(r'\s+den (?:qh )?(20\d{2})',tail)
    if r:return set(range(start,int(r[1])+1))
    # Comma-separated cohort list; don't pick up academic years in prose.
    literal=re.search(r'(?i)QH[- ]*(20\d{2})((?:\s*,\s*(?:QH[- ]*)?20\d{2})*)',s)
    return {int(x) for x in re.findall(r'20\d{2}',literal[0])} if literal else {start}

def parse_rates(root,year):
    name,count,pin=SOURCES[year]; rel=f'data/raw/uet/markdown/{year}/{name}'
    raw=(Path(root)/rel).read_bytes(); text=raw.decode('utf-8-sig').replace('\r\n','\n')
    normalized=hashlib.sha256(text.encode()).hexdigest()
    if normalized!=pin:raise ValueError('Scholarship source changed; review required: '+rel)
    records=[]; group=None; grades=[]
    for line in text.splitlines():
        if year==2023 and not line.lstrip().startswith('|') and re.match(r'^\s*(?:#\s*)?\**[123]\.\s*Đối với',line,re.I):group=group_of(line)
        if not line.strip().startswith('|'):continue
        cells=[clean(c) for c in line.strip().strip('|').split('|')]
        if cells and all(re.fullmatch(r'[-: ]+',c) for c in cells):continue
        if cells and norm(cells[0]) in ('khoa hoc','chuong trinh dao tao'):
            grades=[]
            for c in cells[1:]:
                n=norm(c); matches=[g for g in GRADES if f' {g} ' in f' {n} ']
                if len(matches)!=1 or 'dong thang' not in n:raise ValueError('Unrecognized rate header')
                grades.append(matches[0])
            continue
        if not cells or not grades:continue
        if year==2025:group=group_of(cells[0])
        cy=cohorts(cells[0]); sg=subgroup(cells[0]); values={}
        if not group or not cy or len(cells)!=len(grades)+1:raise ValueError('Invalid scholarship row: '+line)
        for grade,c in zip(grades,cells[1:]):
            if not re.fullmatch(r'\d{1,3}(?:\.\d{3})+(?:đ)?',c):raise ValueError('Invalid rate: '+c)
            values[grade]=int(re.sub(r'\D','',c))
        records.append(dict(group=group,cohorts=cy,subgroup=sg,scope=cells[0],values=values))
    if len(records)!=count:raise ValueError(f'Incomplete rate table: {len(records)}/{count}')
    return records,rel,hashlib.sha256(raw).hexdigest(),normalized

def is_rate_query(question):
    q=norm(question)
    if not re.search(r'\b(?:hoc bong|kkht)\b',q) or not re.search(r'\b(?:muc|dinh muc|bao nhieu tien|bao nhieu dong|so tien)\b',q):return False
    if re.search(r'\b(?:hoc phi|dieu kien|du dieu kien|xet cap|canh bao|ngoai le|so sanh|chenh lech|tang|giam|mien|du doan|thac si|tien si|hutech|tphcm|tp ho chi minh|sinh vien trong lop|lop minh|lop toi)\b',q):return False
    return True

def lookup_rates(root,question):
    if not is_rate_query(question):return None
    q=norm(question)
    # Cohort and academic year are independent dimensions. Remove cohort expressions first.
    yeartext=re.sub(r'(?i)QH[- ]*20\d{2}(?:\s*,\s*(?:QH[- ]*)?20\d{2})*(?:\s+đến\s+(?:QH[- ]*)?20\d{2})?', '', question)
    years=re.findall(r'\b(20\d{2})\s*[-–/]\s*(20\d{2})\b',yeartext)
    if years:
        if len(years)!=1 or int(years[0][1])!=int(years[0][0])+1:return None
        y=int(years[0][0]); remainder=re.sub(r'\b20\d{2}\s*[-–/]\s*20\d{2}\b','',yeartext)
        if re.search(r'\b20\d{2}\b',remainder):return None
    else:
        ys=set(map(int,re.findall(r'\b20\d{2}\b',yeartext)))
        if len(ys)!=1:return None
        y=ys.pop()
    if y not in SOURCES:return None
    group=group_of(question); cy=cohorts(question); sg=subgroup(question)
    # Multiple programme scopes require disambiguation, not the first match.
    if group!='standard' and re.search(r'\b(?:chuong trinh|he) (?:dao tao )?chuan\b',q):return None
    if group=='combined' or (group in ('tt23','dmktkt') and re.search(r'\b(?:clc|chat luong cao) (?:nganh |thuoc nganh )?(?:cntt|cong nghe thong tin)\b',q)):return None
    if len(re.findall(r'(?i)QH[- ]*20\d{2}',question))>1 and not re.search(r'(?i)QH[- ]*20\d{2}\s+đến\s+QH[- ]*20\d{2}',question):return None
    grades=[g for g in GRADES if f' {g} ' in f' {q} ']
    if not group or not cy or len(grades)!=1:return None
    rows,rel,sha,normalized=parse_rates(root,y)
    grade=grades[0]
    candidates=[r for r in rows if (r['group']==group or (r['group']=='combined' and group in ('tt23','dmktkt'))) and cy<=r['cohorts'] and (r['subgroup'] is None or r['subgroup']==sg)]
    if len(candidates)!=1 or grade not in candidates[0]['values']:return None
    r=candidates[0]; val=f"{r['values'][grade]:,}".replace(',','.')
    return {'answer':f"Theo bảng định mức học bổng KKHT UET – ĐHQGHN năm học {y}-{y+1}:\n• {GROUPS[r['group']]} — {r['scope']}, loại {GRADES[grade]}: {val} đồng/tháng.\nĐây là định mức, không phải xác nhận sinh viên chắc chắn được cấp học bổng.", 'year':y,'path':rel,'sha256':sha,'normalized_sha256':normalized,'row_count':1,'table_kind':'scholarship_rate','source_url':('https://uet.edu.vn/quy-dinh-muc-hoc-bong-khuyen-khich-hoc-tap-cho-sinh-vien-dai-hoc-he-chinh-quy-trong-nam-hoc-2025-2026/' if y==2025 else None)}


def scoped_rate(root,question):
    from reviewed_sources import cohort_values,rate_value,RATE_LABELS
    from advisor_source_precision import document,src
    n=norm(question);has=lambda pat:bool(re.search(r'\b(?:'+pat+r')\b',n))
    if not has('hoc bong|kkht') or not has('bao nhieu|may tien|muc|dinh muc|so tien|chenh nhau|chenh lech') or has('hoc phi|dieu kien|du dieu kien|xet cap|nhan duoc|thuc nhan|thac si|tien si|nghi dinh|tai tro|hutech|ulis|uit|bach khoa|ca nam|moi ky|hoc ky|tin chi|mien|giam'):return None
    cy=cohort_values(n);pairs=re.findall(r'\b(20\d{2})\s*[-–—/]\s*(20\d{2})\b',question);grades=[g for g in GRADES if has(g)]
    if len(cy)!=1 or len(pairs)!=1 or len(grades)!=1 or has('quyet dinh|qd|nd 179'):return None
    c=next(iter(cy));y,z=map(int,pairs[0]);grade=grades[0]
    if z!=y+1 or c>y or set(map(int,re.findall(r'\b20\d{2}\b',n)))-{c,y,z}:return None
    groups=[k for k,p in [('standard','chuan'),('dmktkt','dmktkt|dinh muc kinh te ky thuat'),('tt23','tt 23|tt23|thong tu 23'),('clc_cntt','clc cntt|clc nganh cntt|chat luong cao cntt')] if has(p)]
    # Keep legacy handling of follow-ups, single supported 2025/26 amounts and ambiguous groups.
    compare=has('chenh nhau|chenh lech|so sanh');alias=has('may tien|may dong|bao nhieu mot thang')
    if len(groups)!= (2 if compare else 1) or (not compare and not alias and y!=2023):return None
    if compare and (set(groups)!={'standard','dmktkt'} or c==2022):return None
    sg=subgroup(n);out=[];sources=[]
    for g in groups:
        if y==2023:
            rows,rel,h,_=parse_rates(root,y);document(root,rel)
            matches=[v for v in rows if (v['group']==g or v['group']=='combined' and g in ('tt23','dmktkt')) and c in v['cohorts'] and (v['subgroup'] is None or v['subgroup']==sg)]
            if len(matches)!=1 or grade not in matches[0]['values']:return None
            val=matches[0]['values'][grade];source=src(rel,h)
        elif y in (2025,2026):
            if c==2022:return None # use narrower existing reviewed rules for 2022 subdivisions
            rec,val=rate_value(root,y,g,c,sg,grade)
            source=dict(src(rec['source_path'],rec['source_sha']),source_url=rec['source_url'])
        else:return None
        out.append((RATE_LABELS[g],val));sources.append(source)
    fmt=lambda x:f'{x:,}'.replace(',','.')
    text=f'Định mức KKHT loại {GRADES[grade]}, khóa QH-{c}, năm học {y}–{z}:\n\n'+'\n'.join(f'- {k}: **{fmt(v)} đồng/tháng**.' for k,v in out)
    if compare:text+=f'\n\nChênh lệch: **{fmt(abs(out[0][1]-out[1][1]))} đồng/tháng**.'
    return text+'\n\nĐây là định mức công bố, không phải số tiền thực nhận.',list({x['source_path']:x for x in sources}.values())
