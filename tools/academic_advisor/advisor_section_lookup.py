"""Read bounded, pinned public source sections. No personal decisions or hold bypass."""
import re
from pathlib import Path
from quality import norm
from advisor_source_precision import public_result,src
from advisor_grounded_answer import PRIVATE,UNSAFE,qd_candidates
from advisor_evidence import fresh_ledger
from advisor_public_sections import read_source,PG,PINS

ADM='data/raw/uet/markdown/2026/thong_tin_tuyen_sinh_2026.md'
ADM_PIN='98f2c2bae751a63560e7b5ca9f50c7be56ff0a46'

def has(n,p):return bool(re.search(r'\b(?:'+p+r')\b',n))

def public(q):
    n=norm(q)
    # Only a generic evaluation criterion; not an applicant's private file.
    n=re.sub(r'\bdanh gia ho so\b','danh gia tieu chi',n)
    return 5<=len(q)<=700 and not PRIVATE.search(n) and not UNSAFE.search(n) and not has(n,r'cua em|cua toi|cua minh|cua co|lop|gui don|phe duyet|bo qua|gia mao|sua diem') and not re.search(r'\S+@\S+|https?://',q)

def qd(root,q):
    n=norm(q)
    if has(n,r'hoc phi|hoc bong|tuyen sinh|thac si|tien si|ctdt|so sanh quy che|thay doi|hieu luc') :return None
    # Explicit topic anchors select full clauses, not generated paraphrases.
    if has(n,r'tu chon tu do') and has(n,r'dang ky|cpa|diem trung binh|tinh diem|tinh vao|phu luc van bang') and not has(n,r'hoc lai|cai thien|khoi luong|toi da|toi thieu|bao nhieu tin chi|rut|tot nghiep som|hoc ky phu'):
        refs={(21,2)}
    elif has(n,r'rut (?:bot )?(?:hoc phan|mon hoc)|huy hoc phan') and has(n,r'thoi han|thu tuc|lam gi|ngung hoc|hoc ky chinh|hoc ky phu|khi nao') and not has(n,r'canh bao|cpa|gpa|hoc lai|cai thien|toi da|toi thieu|dang ky them'):
        refs={(23,2),(23,3)}
    else:return None
    # Same verified edition/temporal guard used by the generic retrieval route.
    items=qd_candidates(root,q,fresh_ledger(Path(root)))
    picked=[p for p in items if (p.article,p.paragraph) in refs]
    if {(p.article,p.paragraph) for p in picked}!=refs:return None
    sources=[dict(src(p.path,p.sha),source_url=p.url) for p in picked[:1]]
    text='theo các khoản liên quan trong QĐ 3626 năm 2022:\n\n'+'\n\n'.join('**'+p.title+'**\n'+p.text for p in picked)+'\n\nCần đối chiếu phạm vi khóa và hướng dẫn của đơn vị đào tạo. Đây là nội dung quy chế, không phải quyết định cho một hồ sơ cụ thể.'
    r,d=public_result(text,sources,'policy_section_reference');r['metadata']['articles']=[{'article':p.article,'clause':p.paragraph} for p in picked];return r,d

def admission(root,q):
    n=norm(q)
    if not has(n,r'xet tuyen|tuyen sinh') or has(n,r'thac si|tien si|hoc phi|hoc bong|diem chuan|chi tieu|so sanh|quy doi bao nhieu|bao nhieu diem|han nop|dang ky ho so'):return None
    # Year of admission, not year of taking a test.
    ys=set(re.findall(r'\b(?:xet tuyen|tuyen sinh)(?:\s+(?:dai hoc|uet|dhqghn|chinh quy)){0,4}\s+(?:nam\s+)?(20\d{2})\b',n))
    all_years=set(re.findall(r'\b20\d{2}\b',n))
    if not ys:ys=all_years
    if ys!={'2026'}:return None
    methods=[x for x in ('hsa','sat') if has(n,x)]
    english=has(n,r'chung chi tieng anh|ielts|toefl')
    if english and not methods and has(n,r'dung|su dung|quy doi|cong diem|thoi han|gia tri'):keys=[4]
    elif methods and not english and has(n,r'thoi han|han su dung|con han|dieu kien|yeu cau|gia tri|kiem tra|co the dung|co dung duoc|su dung duoc|dung duoc'):keys=[2 if x=='hsa' else 3 for x in methods]
    else:return None
    t,sha=read_source(root,ADM,ADM_PIN,git=True)
    t=t.replace('*','').replace('_','').replace('#','')
    pieces=[]
    for k in keys:
        m=re.search(r'\b2\.2\.'+str(k)+r'\.\s*([^|]+?)(?=\b2\.2\.[2-5]\.\s|\n\s*Bảng|\Z)',t,re.S|re.I)
        if not m:return None
        v=' '.join(m[1].split());v=v.rstrip(':')
        if not 50<=len(v)<=1300:return None
        pieces.append(f'**Mục 2.2.{k}.** '+v)
    if keys==[4]:
        note=re.search(r'Ghi chú:\s*(.*?)(?=2\.2\.5\.)',t[m.end():],re.S|re.I)
        if note and 20<=len(note[1])<=500 and '4 kỹ năng' in note[1]:pieces.append('**Ghi chú:** '+' '.join(note[1].split()))
    else:pieces.append('Đối chiếu ngày thi cụ thể với thời hạn sử dụng tại đợt xét tuyển; chỉ biết năm thi chưa đủ để xác nhận kết quả còn hạn.')
    return public_result('thông tin tuyển sinh đại học UET năm 2026 ghi:\n\n'+'\n\n'.join(pieces)+'\n\nTheo bản lưu; không xác nhận đủ điều kiện hoặc trúng tuyển cá nhân.',[src(ADM,sha)],'admission_method_section')

def pg_scoring(root,q):
    n=norm(q)
    if not has(n,r'tuyen sinh|du tuyen|xet tuyen') or not has(n,r'thac si') or has(n,r'tien si|hoc phi|hoc bong|le phi|ngoai ngu|so sanh|diem cua|tinh diem|diem cua em') or set(re.findall(r'\b20\d{2}\b',n))!={'2026'} or not has(n,r'thang diem|phan bo diem|cach cham|diem phong van|danh gia ho so'):return None
    t,sha=read_source(root,PG,PINS[PG],git=True)
    t=' '.join(t.replace('\\.','.').replace('\\)',')').replace('\\+','+').replace('\\-','-').split())
    m=re.search(r'I\. TUYỂN SINH BẬC THẠC SĨ\b(.*?)II\. TUYỂN SINH BẬC TIẾN SĨ\b',t,re.S)
    if not m:return None
    sec=re.search(r'\b3\. Xét tuyển\s+(.*?)(?=\b3\.1\. Đánh giá hồ sơ)',m[1],re.I)
    end=re.search(r'Người đạt yêu cầu xét tuyển phải có[^.]{10,350}\.',m[1],re.I)
    if not sec or not end or not 80<=len(sec[1])<=900:return None
    # Preserve source table labels/numbers without guessing missing cells.
    return public_result('thang điểm xét tuyển thạc sĩ UET năm 2026, mục 3:\n\n'+sec[1]+'\n\n**Điều kiện đạt:** '+end[0]+'\n\nĐây là thông tin của bản lưu, không phải kết quả xét tuyển cá nhân.',[src(PG,sha)],'postgraduate_scoring_section')

def route(root,q,prior):
    if prior or not public(q):return None
    for fn in (qd,admission,pg_scoring):
        try:
            r=fn(root,q)
            if r:return r
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):continue
    return None
