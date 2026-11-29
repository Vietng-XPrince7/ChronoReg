"""Program-level public curriculum explorer. Read verified records, not ranked snippets.
A program catalogue is not an approval of legal effect or personal eligibility.
"""
import re
from pathlib import Path
from quality import norm
from advisor_pipe_tables import normalize_pipe_tables
from advisor_source_quality import section_label,repair_words,section_id,section_depth
from advisor_course_reference import catalog,eligible,excluded,read_source,read_rows,cells,CODE,ordinal
from advisor_source_precision import PROGRAMS,programs,public_result,src
from advisor_structured_corpus import cleaned,aligned_credit_tables,identifier,INJECT,SUSPICIOUS


def has(n,p):return bool(re.search(r'\b(?:'+p+r')\b',n))


def query(q):
    from reference_knowledge import safe_public
    n=norm(q)
    # Alias is limited to a named degree, never generic artificial intelligence.
    n=re.sub(r'\bnganh ai\b','nganh tri tue nhan tao',n)
    n=re.sub(r'\bnganh it\b','nganh cong nghe thong tin',n)
    if not safe_public(n) or CODE.search(q):return None
    wanted=programs(n)
    if len(wanted)!=1:return None
    if has(re.sub(r'\bkien thuc chuyen nganh nao\b','kien thuc chuyen nganh',re.sub(r'\bkhoa tuyen sinh\b','khoa',n)),r'nen|tu van|lo trinh|ke hoach|hoc phi|hoc bong|diem chuan|xet tuyen|tuyen sinh|quy che|gpa|cpa|tien quyet|tuong duong|chuyen doi|hoc lai|mien|duoc dang ky|du dieu kien|tot nghiep som|dieu kien tot nghiep|hoc ky|hoc ki|nam hoc|thac si|tien si|chuan dau ra|muc tieu|viec lam|nghe nghiep|so sanh|doi chieu|vi sao|tai sao|cua toi|cua em|cua minh|cua co|lop|truong hop|neu|gia su|chat luong cao|clc|nhat ban|tieng anh|chuyen nganh nao|so sanh|khac nhau'):return None
    overview=has(n,r'noi dung (?:cua )?chuong trinh dao tao|chuong trinh dao tao|ctdt|khung chuong trinh|cau truc|khoi kien thuc|hoc nhung gi|hoc gi|hoc nhung mon nao|hoc nhung mon gi|hoc mon gi|hoc mon nao|hoc cac mon gi|gom nhung gi|gom cac mon nao|gom cac hoc phan nao|gom nhung mon nao|gom nhung mon gi|gom nhung hoc phan nao|gom nhung hoc phan gi|cac mon hoc|danh sach (?:day du |tat ca |toan bo )?(?:mon|hoc phan)|liet ke (?:day du |tat ca |toan bo )?(?:mon|hoc phan)|cac hoc phan|kien thuc chuyen nganh|(?:khoa luan|hoc phan thay the).{0,50}khoi|dinh huong(?: chuyen sau| chuyen nganh)?|huong chuyen sau')
    if not overview:return None
    # Leave individual course lookup, totals-only, and unrelated compound questions to existing tools.
    if has(n,r'bao nhieu tin chi|tong tin chi|tong so tin chi') and not has(n,r'noi dung|cau truc|khoi kien thuc|khung chuong trinh|cac mon|cac hoc phan|(?:khoa luan|hoc phan thay the).{0,50}khoi'):return None
    if has(n,r'(?:hoc phan|mon hoc|mon) .{1,90} (?:la gi|bao nhieu|co ma|co may|may tin chi)') and not has(n,r'(?:cac hoc phan|cac mon).{0,40}(?:thuoc|trong|theo) (?:dinh huong|huong)'):return None
    years=set(map(int,re.findall(r'\b20\d{2}\b',n)))|{1955+int(v) for v in re.findall(r'\bk(6[4-9]|7[01])\b',n)}
    if len(years)>1 or any(y<2019 or y>2026 for y in years):return None
    mode='full' if has(n,r'danh sach|liet ke|tat ca|day du|toan bo') else 'overview'
    subset='bat buoc' if has(n,r'bat buoc') else 'tu chon' if has(n,r'tu chon') else None
    if has(n,r'bat buoc') and has(n,r'tu chon'):subset=None
    if has(n,r'dinh huong(?: chuyen sau| chuyen nganh)?|huong chuyen sau') and not has(n,r'noi dung|khung chuong trinh|danh sach|liet ke|cac mon|hoc phan'):mode='directions'
    if mode=='overview' and not subset and has(n,r'khoi kien thuc') and has(n,r'bao nhieu tin chi|may tin chi|moi khoi|tung khoi') and not has(n,r'mon|hoc phan|tieu bieu'):mode='blocks'
    return next(iter(wanted)),next(iter(years),None),mode,subset


def bounds(r):
    if r.get('collection')=='official_uet_extractions':
        a,b=r.get('cohort_from'),r.get('cohort_to')
        return (a,b) if type(a) is int and (b is None or type(b) is int) else None
    hint=r.get('cohort_hint_unverified') or '';ys=list(map(int,re.findall(r'20\d{2}',hint)))
    if len(ys)==2 and ys[0]<=ys[1]:return tuple(ys)
    if len(ys)==1:return ys[0],None if 'onward' in hint else ys[0]
    return None


def scope_label(r):
    a,b=bounds(r)
    return f'QH-{a} trở đi' if b is None else f'QH-{a}' if a==b else f'QH-{a}–{b}'


def safe(s):
    return bool(s) and len(s)<=350 and not (identifier(s) or INJECT.search(norm(s)) or SUSPICIOUS.search(norm(s)) or re.search(r'[<>]|https?://|\ufffd|\S+@\S+',s))


def summary(text):
    """Explicit total and top-level blocks; no course sums, no guessed columns."""
    out=[];seen=set();active=False;table=False
    # Recover a clipped credit unit only when a matching Roman top-level
    # row in the same source confirms both the subject and the number.
    confirmed={}
    for raw in text.splitlines():
        c=cells(cleaned(raw))
        if not c or len(c)<4 or not re.fullmatch(r'[IVXL]+',c[0]) or not re.fullmatch(r'\d{1,3}',c[3]) or any(c[4:]):continue
        label=norm(c[1]+' '+c[2]);m=re.search(r'(?:linh vuc|nhom nganh|khoi nganh)$',label)
        if m and label.startswith('khoi kien th'):confirmed.setdefault(m[0],set()).add(int(c[3]))
    def add(label,v):
        if re.match(r'^[\s*_-]*\+',label):return  # explicitly nested sub-block
        label=' '.join(label.strip(' -*_+').split());n=norm(label)
        if not safe(label) or not 1<=int(v)<=300:return
        if has(n,r'^tong(?: cong| so(?: tin chi)?| tin chi)?(?: cua chuong trinh dao tao)?'):
            # Keep source exclusions if present instead of shortening them away.
            kind='total'
        elif n.startswith('khoi kien thuc') and not has(n,r'bat buoc|tu chon'):kind='block'
        else:return
        key=(n,int(v))
        if key not in seen:seen.add(key);out.append((kind,label,int(v)))
    # Rejoin split OCR section titles and the explicitly labelled compact summary
    # table, preserving column boundaries rather than treating course credits as totals.
    for raw in aligned_credit_tables(text):
        s=cleaned(raw);n=norm(s)
        if s.startswith('|'):
            cs=cells(s); joined=norm(' '.join(cs)).replace(' ','')
            if re.fullmatch(r'1tomtat(?:yeucau)?chuongtrinhdaotao',joined):
                active=True;table=False;continue
            if re.fullmatch(r'2khungchuongtrinhdaotao',joined):
                active=False;table=False;continue
        if has(n,r'tom tat (?:yeu cau )?chuong trinh dao tao'):active=True;table=False;continue
        if has(n,r'khung chuong trinh dao tao') and not s.startswith('|'):active=False
        if not active:continue
        if s.startswith('|'):
            c=cells(s)
            if len(c)>=2 and norm(c[0]) in ('stt','so tt'):
                labels=[norm(x) for x in c[1:] if x]
                table=(' '.join(labels) in ('noi dung so tc','noi dung so tin chi'))
                continue
            # Older PDF summaries explicitly label the unit in their final cell;
            # unlike a bare number this can be read without STT/credit header.
            nonempty=[v for v in c if v]
            if len(nonempty)>=2:
                m=re.fullmatch(r'(\d{1,3})\s*tín chỉ\s*:?',nonempty[-1],re.I)
                if m:
                    label=' '.join(nonempty[:-1]);label=re.sub(r'^[-–— ]+','',label)
                    add(label,m[1])
            if table and len(c)>=2 and (re.fullmatch(r'[IVXL]+',c[0]) or not c[0]):
                vals=[v for v in c[1:] if v]
                if len(vals)==2 and re.fullmatch(r'\d{1,3}',vals[1]):add(vals[0],vals[1])
                elif len(vals)==1:
                    # A single OCR cell contains label + aligned number. Require a
                    # literal multi-space gap in the original cell (not normalized text).
                    rawcells=raw.strip()[1:-1].split('|')
                    nonempty=[re.sub(r'[*_]','',v).strip() for v in rawcells[1:] if v.strip(' *_')]
                    if len(nonempty)==1:
                        m=re.fullmatch(r'(.+?)\s{2,}(\d{1,3})',nonempty[0])
                        if m:add(m[1],m[2])
            continue
        table=False
        # Team-upload format: explicit '... N tín chỉ'. Preserve parentheticals.
        if re.match(r'^[\s*_-]*\+',s):continue
        clipped=re.fullmatch(r'[-*_ ]*(Khối kiến thức.+?)\s+(\d{1,3})\s*tín ch\s*[*_ ]*',s,re.I)
        if clipped:
            anchor=re.search(r'(?:linh vuc|nhom nganh|khoi nganh)$',norm(clipped[1]))
            if anchor and confirmed.get(anchor[0])=={int(clipped[2])}:add(clipped[1],clipped[2])
            continue
        m=re.fullmatch(r'\s*[-+*_ ]*(.+?)\s*:?\s+(\d{1,3})\s*tín chỉ\s*[:*_ ]*',s,re.I)
        if m:add(m[1],m[2])
        # Some source tables contain nonbreaking-space separators: converter
        # only activates on explicit header. Accept Roman top-level labels here.
        m=re.fullmatch(r'(?:[IVXL]+\s{2,})?(Tổng(?: cộng)?|Khối kiến thức[^|]+?)\s{2,}(\d{1,3})',s,re.I)
        if m:add(m[1],m[2])
    return out


def grouped_rows(text,official):
    """Use the established validated credit parser. Group by explicit Roman rows.
    Unknown sections remain unknown; don't reconstruct damaged OCR names.
    """
    rows={r['line']:r for r in read_rows(text,official)};groups=[];state=[];active=not official
    lines=list(normalize_pipe_tables(text))
    # Blank course codes occur in official tables for condition-only courses.
    # Only accept adjacent rows in the same validated four-column layout.
    if official:
        explicit_header=False
        for i,line in enumerate(lines,1):
            c=cells(line)
            if line.startswith('## ') or (not c and line.strip()):explicit_header=False
            if [norm(x) for x in c]==['stt','ma hoc phan','hoc phan','so tin chi','ly thuyet','thuc hanh','bai tap','tu hoc','ma hoc phan tien quyet']:
                explicit_header=True
            elif c and norm(c[0]) in ('stt','so tt'):explicit_header=False
            if len(c)<4 or not ordinal(c[0]) or c[1] or not safe(c[2]) or not re.fullmatch(r'\d{1,2}',c[3]) or not 1<=int(c[3])<=30:continue
            j=i-1
            while j in range(1,i) and j not in rows:
                prev=cells(lines[j-1])
                if len(prev)!=len(c) or not ordinal(prev[0]) or prev[1]:break
                j-=1
            anchor=rows.get(j)
            if (explicit_header and len(c)==9) or (anchor and anchor['layout']=='four' and len(cells(lines[j-1]))==len(c)):
                rows[i]={'line':i,'code':'','credits':int(c[3]),'name_excerpt':c[2],'layout':'four','marker':''}
    for i,line in enumerate(lines,1):
        if official and re.match(r'^##\s+',line):
            active=norm(line)=='noi dung chuong trinh dao tao';state=[]
        if not active:continue
        c=cells(line)
        if len(c)>=3 and section_id(c[0]) and not CODE.search(' '.join(c[1:3])):
            label=section_label(c,cells(lines[i-2]) if i>1 else [])
            label=re.sub(r'\s+\d{1,3}$','',label)
            # Remove credit cells from a merged group header; do not guess damaged words.
            if 'khoi kien thuc' in norm(label) and len(c)>=4 and not c[2] and i<len(lines):
                nxt=cells(lines[i]);parts=[v for v in nxt[1:] if v] if nxt and not nxt[0] else []
                if len(parts)==1 and not CODE.search(parts[0]) and not re.search(r'\d',parts[0]) and safe(parts[0]):label+=' '+parts[0]
            depth=section_depth(c[0]);state=[(d,x) for d,x in state if d<depth]
            if safe(label) and has(norm(label),r'khoi kien thuc|khoi kien theo linh vuc|nhom (?:cac )?hoc phan|bat buoc|tu chon|lua chon|thuc tap|khoa luan|do an|dinh huong|chuyen nganh|chuyen sau|kien thuc bo tro|cac hoc phan bo tro|co so nganh'):
                state.append((depth,label))
            else:state.append((depth,'Nhóm '+c[0]+' (nhãn chưa rõ)'))
        # Explicit direction subheading inside a group: preserve rather than
        # flattening every elective into a single undifferentiated list.
        if len(c)>=3 and not c[0] and not c[1] and all(not v for v in c[3:]) and safe(c[2]) and norm(c[2]).startswith(('dinh huong ','khoi thay the ')):
            state=[(d,x) for d,x in state if d!=99]+[(99,c[2])]
        r=rows.get(i)
        if not r:continue
        name=r['name_excerpt']
        if not safe(name):continue
        # Keep literal bilingual name; do not mistake an English-only OCR fragment for a reconstructed Vietnamese name.
        group=' — '.join(x for _,x in state) or 'Học phần đọc được (chưa xác định nhóm)'
        groups.append((group,r))
    return groups


def direction_matches(q,rows):
    """Match a named direction against source labels, including literal acronyms.
    Return None for generic overview, empty list for an unknown named direction.
    """
    n=norm(q)
    if not has(n,r'cac hoc phan|cac mon|nhung mon|nhung hoc phan|mon nao|hoc phan nao|danh sach|liet ke'):return None
    if not has(n,r'(?:thuoc|trong|theo) (?:dinh huong|huong)'):return None
    names=list(dict.fromkeys(g.split(' — ')[-1] for g,v in rows if has(norm(g.split(' — ')[-1]),r'dinh huong|huong chuyen sau|chuyen nganh|chuyen sau ve')))
    candidates=[]
    for name in names:
        label=re.sub(r'^(?:(?:kien thuc |khoi kien thuc |cac hoc phan )?dinh huong(?: chuyen sau)?|(?:cac hoc phan )?chuyen sau|huong chuyen sau|chuyen nganh) (?:ve )?','',norm(name))
        # Literal phrase or token from the source label; never infer equivalence.
        tail=re.split(r'\b(?:thuoc|trong|theo) (?:dinh huong|huong)\b',n,maxsplit=1)[-1]
        aliases=[label,norm(re.sub(r'\([^)]*\)', '', name)).removeprefix('dinh huong ').removeprefix('ve ')]+[norm(a) for a in re.findall(r'\b[A-Z][A-Za-z0-9]{1,7}\b',name) if any(c.isupper() for c in a[1:])]
        if any(len(a)>=3 and re.search(r'\b'+re.escape(a)+r'\b',tail) for a in aliases):candidates.append(name)
    return [(g,v) for g,v in rows if g.split(' — ')[-1] in candidates] if len(candidates)==1 else []


def render(root,q):
    parsed=query(q)
    if not parsed:return None
    program,year,mode,subset=parsed;cat=catalog(root);ex=cat.get('owner_excluded_documents',[])
    if not isinstance(ex,list) or any(not isinstance(x,dict) for x in ex):return None
    candidates=[r for r in cat['records'] if ('mmtttdl' if r.get('program_identifier')=='mmtthdl' else r.get('program_identifier'))==program and r.get('content_kind') in ('curriculum','curriculum_content') and bounds(r) and not excluded(r,ex)]
    if not candidates:return None
    other_parts=[r for r in cat['records'] if r.get('program_identifier')==program and r.get('content_kind') in ('overview','learning_outcomes','implementation') and bounds(r) and not excluded(r,ex)]
    selected=[r for r in candidates if eligible(r,year)] if year else [r for r in candidates if bounds(r)[0]==max(bounds(v)[0] for v in candidates)]
    if not selected:return None
    out=['**Nội dung chương trình đào tạo**'];sources=[];missing=[];displayed=0
    if year:out.append(f'Đối chiếu bản dành cho khóa QH-{year}.')
    else:out.append('Chưa nêu khóa: dùng bản có mốc khóa mới nhất trong kho lưu trữ. Các mốc trong kho: '+', '.join(dict.fromkeys(scope_label(r) for r in sorted(candidates,key=lambda x:bounds(x)[0])))+'.')
    if not year and other_parts and max(bounds(r)[0] for r in other_parts)>max(bounds(r)[0] for r in candidates):
        latest=max(bounds(r)[0] for r in other_parts)
        out.append(f'Kho còn có tài liệu giới thiệu/chuẩn đầu ra/hướng dẫn mang nhãn QH-{latest}, nhưng chưa có bảng nội dung CTĐT tương ứng trong catalog này. Danh sách dưới đây thuộc bản cũ hơn; không dùng thay cho khóa mới.')
    for r in selected:
        rel=r['content_path'];label=scope_label(r)
        try:text,h=read_source(root,rel,r['content_sha256'],r['doc_id'])
        except (OSError,ValueError,KeyError,TypeError):missing.append(label+' (chưa đọc được nguồn)');continue
        sums=summary(text);rows=grouped_rows(text,r['collection']=='official_uet_extractions')
        focused=direction_matches(q,rows)
        if focused is not None:
            if not focused:missing.append(label+' (chưa xác định duy nhất hướng được hỏi)');continue
            rows=focused;sums=[];mode='full'
        if mode=='directions':rows=[(g,v) for g,v in rows if has(norm(g),r'dinh huong|huong chuyen sau|chuyen nganh|chuyen sau ve')]
        if subset:rows=[(g,v) for g,v in rows if has(norm(g),'tu chon|lua chon' if subset=='tu chon' else 'bat buoc') and not has(norm(g),'tu chon|lua chon' if subset=='bat buoc' else 'bat buoc')]
        if not sums and not rows:missing.append(label+' (chưa đọc được nội dung có cấu trúc)');continue
        if subset and not rows:missing.append(label+' (chưa xác định được nhóm '+subset+')');continue
        edition=r.get('edition')
        if edition in ('nhãn khóa theo tên tệp của nhóm',):edition=None
        out.append('\n**'+label+'**'+(' ('+edition+')' if edition and safe(edition) else ''))
        if sums and not subset and mode!='directions':
            out.append('\n| Khối lượng ghi trong tài liệu | Tín chỉ |\n|---|---:|')
            for _,k,v in sorted(sums,key=lambda x:x[0]!='total'):out.append('| '+k.replace('|','/')+' | '+str(v)+' |')
        if sums and not subset and mode!='directions':
            totals={v for kind,_,v in sums if kind=='total'}
            blocks=[v for kind,_,v in sums if kind=='block']
            if len(totals)!=1 or (blocks and sum(blocks) not in totals):
                out.append('Các khối đọc được chưa đối chiếu khớp tổng ghi trong nguồn; có thể thiếu hoặc chồng nhóm. Không tự sửa số tín chỉ.')
        by={};seen=set();duplicates=0;raw_lines=list(normalize_pipe_tables(text))
        for group,v in rows:
            # Only suppress identical repeats within the same section of the
            # same edition, never between directions, versions or differing cells.
            key=(group,v['code'],v['name_excerpt'],v['credits'],v.get('marker'),v.get('prerequisite_status'),v.get('prerequisite_cell'),tuple(cells(raw_lines[v['line']-1])[1:]))
            if v['code'] and key in seen:duplicates+=1;continue
            seen.add(key);by.setdefault(group,[]).append(v)
        if mode=='directions':
            names=list(dict.fromkeys(g.split(' — ')[-1] for g in by))
            out.append('**Định hướng ghi trong bảng:**\n'+('\n'.join('- '+v for v in names) if names else 'Chưa đọc được nhãn định hướng rõ ràng; không suy ra ngành không có định hướng.'))
        elif mode=='blocks' and sums:
            pass  # Explicit block-only request: keep the verified summary, not example courses.
        elif by:
            out.append('\n**'+('Danh sách học phần đọc được' if mode=='full' else 'Một số học phần tiêu biểu theo nhóm kiến thức')+'**')
            # In an overview put the domain-specific blocks before generic
            # university requirements; full lists retain document order.
            ordered=list(by.items())
            if mode=='overview':
                def priority(pair):
                    g=norm(pair[0])
                    if 'cot loi nganh' in g or 'kien thuc nganh' in g or g.startswith('nhom v '):return 0
                    if 'co so nganh' in g or 'nhom nganh' in g or g.startswith('nhom iv '):return 1
                    if 'thuc tap' in g or 'tot nghiep' in g:return 2
                    return 3
                ordered.sort(key=priority)
            for group,values in ordered:
                limit=150 if mode=='full' else 2
                take=values[:min(limit,max(0,180-displayed))]
                if not take:break
                if mode=='overview':
                    # Short, readable program description; full list keeps precise row citations.
                    short=group.split(' — ')
                    if len(short)>1:short=short[1:]
                    out.append('- **'+' — '.join(short)+'**: '+ '; '.join(f"{v['name_excerpt']} ({v['code'] or 'không mã'}, {v['credits']} TC)" for v in take)+(f'; còn {len(values)-len(take)} dòng.' if len(take)<len(values) else '.'))
                else:
                    out.append('\n*'+group+'*')
                    for v in take:out.append(f"- {v['name_excerpt']} ({v['code'] or 'không ghi mã'}, {v['credits']} TC; dòng "+', '.join(map(str,v.get('name_source_lines',[v['line']])))+')')
                    if len(take)<len(values):out.append(f'- Còn {len(values)-len(take)} dòng đọc được trong nhóm này.')
                displayed+=len(take)
            if displayed>=180:out.append('Danh sách đã giới hạn 180 dòng; hãy hỏi riêng một nhóm hoặc khóa để xem thêm.')
        else:out.append('Chưa đọc được bảng học phần đủ rõ để liệt kê.')
        if duplicates:out.append(f'Đã ẩn {duplicates} dòng lặp giống nhau trong cùng nhóm; không gộp các định hướng khác nhau.')
        sources.append(dict(src(rel,h),source_url=r.get('source_url'),source_lines=sorted({i for _,v in rows for i in v.get('name_source_lines',[v['line']])})))
    if not sources:return None
    if missing:out.append('Các bản/nhóm chưa đối chiếu: '+'; '.join(missing)+'.')
    if len(sources)>1:out.append('Các bản lưu được giữ riêng; không tự hợp nhất hoặc chọn bản thay thế.')
    out.append('Theo bản lưu, chưa xác nhận hiệu lực hoặc độ đầy đủ; bảng OCR có thể thiếu tên/dòng. Không cộng tất cả môn tự chọn hoặc môn điều kiện vào tổng tích lũy.')
    if subset:out.append('Chỉ liệt kê nhóm có nhãn rõ; học phần ở nhóm chưa xác định bắt buộc/tự chọn không được tự phân loại.')
    if mode=='overview':out.append('Có thể hỏi danh sách học phần đầy đủ theo khóa hoặc chỉ nhóm bắt buộc/tự chọn.')
    result,data=public_result('\n'.join(out),sources,'curriculum_program_overview');result['metadata'].update(knowledge_basis='archived_sources_only',answer_completeness='not_verified',inference_source='deterministic_curriculum_catalog');return result,data


def compare_structure(root,q):
    from reference_knowledge import safe_public
    n=norm(q);wanted=programs(q)
    if not safe_public(q) or len(wanted)!=1 or not has(n,r'so sanh|khac nhau|thay doi') or not has(n,r'cau truc|khung chuong trinh|chuong trinh dao tao|ctdt|khoi kien thuc'):return None
    if has(n,r'hoc phi|hoc bong|tuyen sinh|diem chuan|gpa|cpa|tien quyet|chuan dau ra|quy che|cua em|cua toi|lop|thac si|tien si|nam hoc'):return None
    years=sorted(set(map(int,re.findall(r'\b(?:khoa(?: tuyen sinh)?|qh) (20\d{2})\b',n))))
    if len(years)!=2 or not all(2019<=y<=2026 for y in years) or set(map(int,re.findall(r'\b20\d{2}\b',n)))!=set(years):return None
    name=PROGRAMS[next(iter(wanted))][0];lines=[];sources=[];parts=[]
    for y in years:
        found=render(root,f'Cấu trúc chương trình đào tạo ngành {name} QH-{y}')
        if found:
            r,_=found;lines.append(f'**Khóa {y}**\n'+r['answer']);sources.extend(r['metadata'].get('advisor_sources',[]));parts.append(r)
        else:lines.append(f'**Khóa {y}:** Chưa đọc được bản nội dung tương ứng; không lấy khóa khác thay thế.')
    if not sources:return None
    # Summarize only when exactly one intact edition per year is available.
    # The existing renderer remains the authority for source holds and totals.
    if len(parts)==2 and all(len(x['metadata'].get('advisor_sources',[]))==1 and not any(k in x['answer'] for k in ('Các bản/nhóm chưa đối chiếu','chưa đọc được nguồn')) for x in parts):
        tables=[re.findall(r'(?m)^\| (.+?) \| (\d{1,3}) \|$',x['answer']) for x in parts]
        totals=[[int(v) for k,v in t if norm(k).startswith('tong')] for t in tables]
        if all(len(v)==1 for v in totals) and all(len(t)>1 for t in tables):
            a,b=(v[0] for v in totals);diff=b-a
            lead=f'Khóa {years[0]} có **{a} tín chỉ**, khóa {years[1]} có **{b} tín chỉ** theo tổng ghi trong tài liệu. '+(f'Khóa {years[1]} '+('tăng' if diff>0 else 'giảm')+f' {abs(diff)} tín chỉ.' if diff else 'Tổng số tín chỉ không thay đổi.')
            concise=[lead]
            for y,t,part in zip(years,tables,parts):
                concise.append(f'**Khóa {y} — cấu trúc ghi trong CTĐT**\n'+'\n'.join(f'- {k}: {v} tín chỉ' for k,v in t if not norm(k).startswith('tong')))
                if 'chưa đối chiếu khớp tổng' in part['answer']:concise.append(f'Các khối đọc được của khóa {y} chưa cộng khớp tổng ghi trong nguồn; có thể thiếu hoặc chồng nhóm. Không tự sửa số tín chỉ.')
            # Compare named groups without inferring course equivalence or complete coverage.
            names=[[v for v in re.findall(r'(?m)^- \*\*(.+?)\*\*:',x['answer']) if has(norm(v),r'dinh huong|nhom cac hoc phan ve')] for x in parts]
            if all(names):
                concise.append('**Nhóm chuyên sâu được nêu trong hai bảng**\n'+ '\n'.join(f'- Khóa {y}: '+ '; '.join(dict.fromkeys(v.split(' — ')[-1] for v in ns))+'.' for y,ns in zip(years,names)))
            concise.append('Bạn có thể hỏi tiếp về một nhóm học phần cụ thể.')
            lines=concise
    r,d=public_result('\n\n'.join(lines)+'\n\nCác khối có thể đổi tên giữa hai bản; không cộng hoặc suy diễn tương đương.',list({s['source_path']:s for s in sources}.values()),'curriculum_structure_comparison')
    r['metadata'].update(inference_source='deterministic_curriculum_catalog',answer_completeness='not_verified');return r,d


def route(root,q,prior):
    if prior and prior.get('kind') not in ('public_year','general_knowledge','grounded_public'):return None
    try:return compare_structure(root,q) or render(root,q)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):return None
