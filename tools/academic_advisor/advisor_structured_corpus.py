"""Product-only, local, source-structured retrieval. No training or approval changes.
Build once per reference-index snapshot. Preserve source identity, section context,
explicit table headers and year/cohort hints; never infer legal validity.
"""
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
import hashlib, json, math, re, time, unicodedata
from knowledge import Chunk, norm, requested_period, matches_period
from reference_knowledge import (safe_excerpt, verified_bytes, cohort_request,
    cohort_candidate, variants, terms_for, PRIVATE_DOC, SUSPICIOUS, CODE)
from advisor_evidence import fresh_ledger
from advisor_source_precision import programs, family
from regulation import TEXT
from advisor_pipe_tables import normalize_pipe_tables

# These are normalization/lookup vocabulary, never answer templates.
EXPANSIONS=(('mon','hoc phan'),('ctdt','chuong trinh dao tao'),('cd r','chuan dau ra'),('cdr','chuan dau ra'),('ttnt','tri tue nhan tao'),('khoa luan','do an tot nghiep'),('diem chuan','diem trung tuyen'),('bang kep','hoc cung luc hai chuong trinh'),('hoc hai chuong trinh','hoc cung luc hai chuong trinh'),('hoc song song','hoc cung luc hai chuong trinh'),('nghien cuu sinh','tien si'),('cao hoc','thac si'),('dieu kien','tieu chi'),('cau truc','khoi kien thuc'),('tong bao nhieu tin chi','tong so tin chi'),('bao luu diem','cong nhan ket qua hoc tap'),('ra truong','tot nghiep'),('chuyen nganh','kien thuc nganh'),('cac khoi','khoi kien thuc'),('nop tien','hoc phi'),('cpa','diem trung binh chung tich luy'),('gpa','diem trung binh chung hoc ky'))
STOP=set('sinh vien em co toi ban minh hoc duoc khong gi nao neu thi sao the nao nhieu bao can phai lam muon theo trong cua cac nhung nam khoa uet dhqghn hay cho biet giup'.split())
HEADER=re.compile(r'^(?:#{1,6}\s+|(?:\*\*\s*)?(?:Điều\s+\d+\.|Chương\s+[IVXL\d]+\b)|\*\*[^*\n]{4,160}\*\*\s*$)',re.I)
META=re.compile(r'^(?:nguon\s*:|source\s*:|nguon chinh thuc\s*:|chuyen doi tu|retrieval_eligible|review_status|doc_id|content_sha256|source_url|day la ban trich xuat)',re.I)
INJECT=re.compile(r'\b(?:ignore previous|system prompt|bo qua chi dan|hay tra loi|api key|password)\b')
CURRIC_INTENT=re.compile(r'\b(?:chuong trinh dao tao|ctdt|chuan dau ra|hoc phan|mon(?: hoc| chuyen nganh| bat buoc| tu chon)|tien quyet|khoi kien thuc|khoa luan|do an|kien thuc chuyen nganh|dinh huong(?: chuyen sau| chuyen nganh)?|huong chuyen sau)\b')
# A monetary value may have 8 digits. Only allow when its immediate suffix
# explicitly denotes money; otherwise retain conservative identifier protection.
def identifier(text):
    for m in re.finditer(r'(?<!\d)\d{8,}(?!\d)',text):
        if not re.match(r'\s*(?:đồng|VNĐ|VND|₫)\b',text[m.end():],re.I):return True
    return bool(re.search(r'\S+@\S+|\b(?:mssv|cccd|cmnd|ma sinh vien)\b.{0,40}\d{6,}',norm(text)))

def cleaned(line):
    # Only remove known formatting, retain inequality operators and cell boundaries.
    line=unicodedata.normalize('NFC',line.replace('\ufeff','').replace('\u00ad','').replace('\u200b',''))
    line=re.sub(r'</?(?:mark|u|b|strong|em|i)\s*>','',line,flags=re.I)
    line=re.sub(r'<br\s*/?>',' / ',line,flags=re.I)
    line=line.replace('<=','≤').replace('>=','≥').replace('&lt;','<').replace('&gt;','>').replace('&amp;','&')
    return line.strip().replace('**','').replace('\\.','.')

def meaningful(text):
    return not (len(text)<25 or re.search(r'\ufffd|<[^>]+>|https?://',text) or identifier(text) or INJECT.search(norm(text)) or SUSPICIOUS.search(norm(text)))

def cells(s):
    if not (s.startswith('|') and s.endswith('|')):return None
    return [x.strip() for x in s[1:-1].split('|')]

def divider(row):return bool(row) and all(re.fullmatch(r':?-{2,}:?',x or '') for x in row)

DEGREE_HEADER=re.compile(r'(?<!\w)(?:[IVXL]+\.\s*)?(?:TUYỂN SINH|ĐÀO TẠO)\s+(?:BẬC|TRÌNH ĐỘ)\s+(?:THẠC SĨ|TIẾN SĨ)\b')

def degree_sections(line):
    marks=list(DEGREE_HEADER.finditer(line))
    if not marks:return [('',line)]
    return ([('',line[:marks[0].start()])] if marks[0].start() else [])+[(m.group(),line[m.start():marks[i+1].start() if i+1<len(marks) else len(line)]) for i,m in enumerate(marks)]

def degree_label(text):
    n=norm(text)
    matches=set(re.findall(r'\b(?:tuyen sinh|dao tao)\s+(?:bac|trinh do)\s+(thac si|tien si)\b',n))
    return next(iter(matches)) if len(matches)==1 else None

def aligned_credit_tables(body):
    """Convert only explicit STT/Nội dung/Số TC summaries into header-row pairs.
    A numeric last field must be separated by >=2 whitespace characters; no
    arithmetic or mapping of an ambiguous column is performed."""
    active=False
    for raw in normalize_pipe_tables(body):
        plain=raw.replace('*','').strip(); n=norm(plain)
        if re.fullmatch(r'stt\s+noi dung\s+so (?:tc|tin chi)',n):
            active=True
            yield '| STT | Nội dung | Số tín chỉ |';yield '|---|---|---|';continue
        if active:
            if not plain:continue
            if plain.startswith('|') or re.match(r'^(?:#|\d+\.\s)',plain):active=False
            else:
                m=re.fullmatch(r'(?:(?P<mark>[IVXL]+(?:\.\d+)*)\s{2,})?(?P<label>[^|]+?)\s{2,}(?P<value>\d{1,3}|[–—-])',plain)
                if m and (m['mark'] or re.search(r'\b(?:tong|bat buoc|tu chon|thuc tap|khoa luan|do an|hoc phan)\b',norm(m['label']))):
                    yield '| '+(m['mark'] or '')+' | '+re.sub(r'\s+',' ',m['label']).strip()+' | '+m['value']+' |';continue
                active=False
        yield raw

def sections(body):
    """Yield (heading, text, type) without inventing values or filling blank cells.
    Markdown table rows are kept with their real column headers; malformed rows
    are marked unavailable rather than interpreted under another header.
    """
    lines=list(aligned_credit_tables(body)); headings=[]; buf=[]; head=''; table=None; groups=[]; aux=[]; table_started=False; i=0; chapter=''; article=''; subsection=''; last_course_row=None
    if lines and lines[0].strip()=='---':
        end=next((j for j in range(1,len(lines)) if lines[j].strip()=='---'),None)
        if end is None:return
        i=end+1
    def flush():
        nonlocal buf
        if buf:
            text='\n'.join(buf).strip();buf=[]
            if text:yield head,text,'prose'
    while i<len(lines):
        raw=lines[i]; line=cleaned(raw); i+=1
        if not line:
            # Preserve clause paragraph boundaries but not page whitespace.
            continue
        if HEADER.match(raw.strip()) or (article and re.fullmatch(r'\d+(?:\.\d+)+\.\s+[^.!?;]{4,100}',line.strip(' *_'))):
            yield from flush(); table=None;groups=[];aux=[];table_started=False;last_course_row=None
            title=re.sub(r'^#+\s*','',line).strip(' *_')
            if raw.lstrip().startswith('#'):
                level=len(raw.lstrip())-len(raw.lstrip().lstrip('#'))
                headings=[x for x in headings if x[0]<level];headings.append((level,title))
                head=' — '.join(x[1] for x in headings)
            else:head=' — '.join([x[1] for x in headings[:1]]+[title])
            # Legal documents often mix Markdown heading levels with bold numbered
            # subheadings. Retain article and audience scope across those changes.
            nt=norm(title)
            if re.match(r'^chuong\s+[ivxl\d]+\b',nt):chapter=title;article='';subsection=''
            elif re.match(r'^dieu\s+\d+\b',nt):article=title;subsection=''
            elif article and re.match(r'^\d+\.\s+\S',nt):subsection=title
            if article:
                head=' — '.join(dict.fromkeys(x for x in (chapter,article,subsection,title) if x))
            # Headings remain navigational metadata, not independent answer facts.
            if len(title)>=15:
                # Inline OCR clauses can share a line with their article number.
                # Unlike a bare heading, a complete unstyled sentence is evidence.
                inline=bool(not raw.lstrip().startswith(('#','*')) and re.match(r'^dieu\s+\d+\.',nt) and re.search(r'[.!?;]$',title) and re.search(r'\b(?:duoc|phai|can|dat|xet|khong|co|la)\b',nt))
                date_fact=bool(re.search(r'\d{1,2}/\d{1,2}/20\d{2}[^\n]{1,8}\d{1,2}/\d{1,2}/20\d{2}',title))
                if date_fact:
                    title=re.sub(r'(?<=\d)\s*[\uf0b8\uf0f7]\s*(?=\d)', ' – ',title)
                    head=re.sub(r'(?<=\d)\s*[\uf0b8\uf0f7]\s*(?=\d)', ' – ',head)
                yield head,title,'prose' if inline or date_fact else 'heading'
            continue
        if line.startswith('>') or META.search(norm(line)) or re.fullmatch(r'\d{1,3}',line):continue
        if len(line)>1250 and not line.startswith('|') and not INJECT.search(norm(line)) and not SUSPICIOUS.search(norm(line)):
            # Flattened PDF-to-text documents may contain public contact details in
            # a single very long line. Segment at explicit headings / bullets first;
            # do not rescue personal-record lists or fragments with identifiers.
            if (PRIVATE_DOC.search(norm(head)) or re.match(r'\s*(?:bang diem|ho so sinh vien)\b',norm(line))) or re.search(r'\b(?:danh sach (?:sinh vien|thi sinh|nguoi hoc|canh bao|buoc thoi hoc)|ket qua hoc tap ca nhan|ho so sinh vien|mssv|cccd|cmnd|ma sinh vien)\b',norm(line)):
                yield from flush();last_course_row=None;yield head,line,'unsafe';continue
            yield from flush();table=None;groups=[];aux=[];table_started=False;last_course_row=None
            for degree,segment in degree_sections(line):
                current_head=' — '.join(x for x in (head,degree) if x)
                parts=re.split(r'(?<=[.!?;])\s+(?=[A-ZÀ-ỸĐ])|\s+(?=[✅❖])|\s+(?=\d{1,2}\.\s+[A-ZÀ-ỸĐ])',segment)
                for part in parts:
                    ws=list(re.finditer(r'\S+',part));start=0
                    while start<len(ws):
                        end=start+1
                        while end<len(ws) and ws[end].end()-ws[start].start()<=1150:end+=1
                        piece=part[ws[start].start():ws[end-1].end()]
                        yield current_head,piece,'unsafe' if identifier(piece) or re.search(r'https?://|https?\\://',piece,re.I) else 'long_prose'
                        if end==len(ws):break
                        start=max(start+1,end-12)
            continue
        if INJECT.search(norm(line)) or SUSPICIOUS.search(norm(line)) or identifier(line):
            yield from flush();last_course_row=None;yield head,line,'unsafe';continue
        row=cells(line)
        if row is not None:
            yield from flush()
            nextrow=cells(cleaned(lines[i])) if i<len(lines) else None
            if divider(row):continue
            if divider(nextrow) and i+1<len(lines):
                following=cells(cleaned(lines[i+1]))
                if following and len(following)==len(row) and not any(re.search(r'\d',x) for x in row) and any(not x for x in row):
                    h=norm(' '.join(following)).replace(' / ',' ')
                    if re.search(r'\bstt\b',h) and re.search(r'\bma hoc phan\b',h) and re.search(r'\bhoc phan\b',h):
                        table=None;groups=[];aux=[];table_started=False;last_course_row=None;i+=1;continue
            if not any(row) and divider(nextrow):
                # PDF page break with an empty placeholder header. Reuse an exact
                # existing course header only for a consecutive literal ordinal,
                # same width, literal course code and credit in fixed columns.
                following=cells(cleaned(lines[i+1])) if i+1<len(lines) else None
                if (table and last_course_row is not None and following and len(following)==len(table)
                    and len(table)>=4 and [norm(v) for v in table[:4]]==['stt','ma hoc phan','hoc phan','so tin chi']
                    and re.fullmatch(r'\d+\.?',following[0]) and int(following[0].rstrip('.'))==last_course_row+1
                    and re.fullmatch(r'(?:UET\.)?[A-Z]{2,3}\d{4}E?',following[1],re.I)
                    and following[2] and re.fullmatch(r'\d{1,2}',following[3]) and 1<=int(following[3])<=30):
                    i+=1;continue
                table=None;groups=[];aux=[];table_started=False;last_course_row=None;i+=1;continue
            # Recognize explicit column labels even in a multi-row PDF header.
            labels=sum(bool(re.search(r'\b(?:stt|ma|ten|diem|tin chi|hoc phan|thoi gian|doi tuong|muc|noi dung|so luong|nganh|khoi|hoc phi|ghi chu|chi tieu|nam hoc|ky hoc|ngay|cong viec|don vi)\b',norm(x))) and not re.search(r'\d',x) for x in row)
            header_like=len(row)>=2 and labels>=2 and not re.search(r'\d',row[0] or '')
            if divider(nextrow) and (header_like or (table is None and len(row)>=2 and all(row) and not any(re.search(r'\d',x) for x in row))):
                table=row;groups=[];aux=[];table_started=False;last_course_row=None;i+=1;continue
            explicit_course_header=bool(re.fullmatch(r'stt',norm(row[0])) and len(row)>=3 and 'ma hoc phan' in norm(row[1]) and 'hoc phan' in norm(row[2]))
            if (table is None and header_like) or explicit_course_header:
                table=row;groups=[];aux=[];table_started=False;last_course_row=None;continue
            if table and not table_started and len(row)<len(table) and all(row) and not any(re.search(r'\d',x) for x in row):
                # Do not fabricate positions for a secondary merged-cell header.
                aux.append(line);continue
            if table and len(row)==len(table):
                table_started=True
                if len(row)>=4 and re.fullmatch(r'\d+\.?',row[0]) and re.fullmatch(r'(?:UET\.)?[A-Z]{2,3}\d{4}E?',row[1],re.I) and row[2] and re.fullmatch(r'\d{1,2}',row[3]) and 1<=int(row[3])<=30:last_course_row=int(row[0].rstrip('.'))
                else:last_course_row=None
                # Structural section labels inside course tables, not inferred
                # course attributes. Roman markers define their hierarchy.
                marker=row[0].strip('*_ ')
                if len(row)>=3 and not row[1] and row[2] and re.fullmatch(r'[IVXL]+(?:\.\d+)*',marker):
                    depth=len(marker.split('.'));groups=[g for g in groups if g[0]<depth];groups.append((depth,row[2]));kind='table_group'
                elif len(row)>=3 and not marker and not row[1] and row[2] and not any(row[3:]):
                    groups=[g for g in groups if g[0]<9];groups.append((9,row[2].strip('* ')));kind='table_group'
                else:kind='table_row'
                label=' — '.join([head]+[x[1] for x in groups]) if groups else head
                txt='| '+' | '.join(table)+' |\n'+'\n'.join(aux)+('\n' if aux else '')+'| '+' | '.join(row)+' |'
                yield label,txt,kind
            else:
                last_course_row=None;yield head,line,'unresolved_table'
            continue
        # Do not reuse a table header across prose or a new section.
        table=None;groups=[];aux=[];table_started=False;last_course_row=None
        if buf and re.match(r'^\d+\.\s+',line):yield from flush()
        if line.startswith('|'):
            # A broken table fragment is not prose and cannot safely map cells.
            yield from flush();yield head,line,'unresolved_table';continue
        if buf and sum(len(x)+1 for x in buf)+len(line)>1150:yield from flush()
        buf.append(line)
    yield from flush()

def terms(text):return {x for x in terms_for(text) if x not in STOP}

def phrases(text):
    words=re.findall(r'[a-z0-9]+',norm(text))
    usable=terms(text)
    return {a+' '+b for a,b in zip(words,words[1:]) if a in usable or b in usable}

def query_words(q):
    n=norm(q); words=terms(n); extra=set()
    for a,b in EXPANSIONS:
        if re.search(r'\b'+re.escape(a)+r'\b',n):extra|=terms(b)
    return words,extra-words

def periods(q):
    # An academic year is identified by its starting year, even when multiple
    # academic years occur in the same comparison. Never turn end years into
    # another archive year. Explicit multi-year ranges without academic-year
    # context retain the previous inclusive semantics.
    clean=re.sub(r'(?i)\bqh[- ]?20\d{2}\b',' ',q)
    if re.search(r'\bnam hoc\b',norm(clean)):
        clean=re.sub(r'(?i)\bkhóa(?:\s+tuyển\s+sinh)?\s+20\d{2}\b',' ',clean)
        clean=re.sub(r'(?i)\bkhoa(?:\s+tuyen\s+sinh)?\s+20\d{2}\b',' ',clean)
    n=norm(clean)
    pairs=list(re.finditer(r'(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)',n))
    if pairs and all(int(m[2])==int(m[1])+1 for m in pairs):
        rest=re.sub(r'(?<!\d)20\d{2}\s*[-–—/]\s*20\d{2}(?!\d)',' ',n)
        standalone=set(map(int,re.findall(r'\b20\d{2}\b',rest)))
        if len(pairs)>1 or 'nam hoc' in n or not standalone:
            return {int(m[1]) for m in pairs}|standalone,not standalone
    years,academic=requested_period(q)
    m=re.search(r'\b(?:tu\s+)?(20\d{2})\s*(?:den|toi|–|-|—)\s*(?:nam\s+)?(20\d{2})\b',n)
    if m and not academic and 0<int(m[2])-int(m[1])<=10:years=set(range(int(m[1]),int(m[2])+1))
    return years,academic


def curriculum_scope(q,wanted=None):
    n=norm(q); wanted=programs(q) if wanted is None else wanted
    curr_n=re.sub(r'\btuyen sinh (?:nam )?20\d{2}\b','khoa',n) if wanted and re.search(r'\b(?:tin chi|tc|chuong trinh|ctdt|hoc phan)\b',n) else n
    curr=bool(wanted and (CURRIC_INTENT.search(curr_n) or re.search(r'\b(?:tong (?:so |cong (?:may |bao nhieu )?)?(?:tin chi|tc)|(?:may|bao nhieu) (?:tin chi|tc)|so (?:tin chi|tc)|kltn|hoc het chuong trinh)\b',curr_n)) and not re.search(r'\b(?:hoc phi|hoc bong|tuyen sinh|xet tuyen|chi tieu|diem chuan|diem trung tuyen|quy che)\b',curr_n))
    if not curr:return False,set(),q
    # Only explicitly labelled cohort comparisons are promoted. Academic-year
    # comparisons must not accidentally become admissions-cohort comparisons.
    cohorts={int(m) for m in re.findall(r'\b(?:qh[- ]?|khoa(?: tuyen sinh)?\s+|tuyen sinh (?:nam )?)(20\d{2})\b',n)}
    cohorts|={1955+int(m) for m in re.findall(r'\bk(6[7-9]|7[01])\b',n)}
    if cohorts and not re.search(r'\bnam hoc\b',n):
        for m in re.finditer(r'\b(?:qh[- ]?|khoa(?: tuyen sinh)?\s+)(20\d{2})\s*(?:va|voi|so voi|den|toi)\s*(?:(?:qh[- ]?|khoa\s+))?(20\d{2})\b',n):
            cohorts.add(int(m[2]))
        searchq=re.sub(r'(?<!\d)20\d{2}(?!\d)',lambda m:' ' if int(m[0]) in cohorts else m[0],q)
    else:searchq=q
    return True,cohorts,searchq

def prepare_scope(q):
    wanted=programs(q)
    return wanted,curriculum_scope(q,wanted)

def pathlabel(path):return norm(path.replace('_',' ').replace('-',' ').replace('/',' '))


def retrieval_family(q):
    n=norm(q)
    if re.search(r'\b(?:nghien cuu sinh|thac si|tien si|cao hoc|sau dai hoc)\b',n) and not re.search(r'\b(?:hoc phi|muc thu|hoc bong|kkht)\b',n):return 'postgraduate'
    return family(q)

def requested_degree(q):
    n=norm(q);d=set()
    if re.search(r'\b(?:thac si|cao hoc)\b',n):d.add('thac si')
    if re.search(r'\b(?:tien si|nghien cuu sinh)\b',n):d.add('tien si')
    if re.search(r'\b(?:dai hoc chinh quy|bac dai hoc|dai hoc nam hoc|hoc phi dai hoc)\b',n) and not re.search(r'\bsau dai hoc\b',n):d.add('dai hoc')
    return next(iter(d)) if len(d)==1 else None

def document_role(q):
    n=norm(q)
    if re.search(r'\b(?:cau truc|khoi kien thuc|tong (?:so |bao nhieu )?tin chi|khung chuong trinh|tom tat chuong trinh)\b',n):return 'structure'
    if re.search(r'\b(?:dieu kien|tieu chi|doi tuong|truong hop nao|khong duoc xet)\b',n):return 'criteria'
    if re.search(r'\b(?:muc thu|dinh muc|muc hoc phi|hoc phi.*bao nhieu|so sanh.*hoc phi)\b',n):return 'value'
    return None

def source_weight(q,c,kind,f,role,degree):
    # Rank source identity and section purpose independently of body word overlap.
    # All paths remain subject to fresh hold, hash, and cohort validation.
    p=pathlabel(c.path); h=norm(c.heading); body=norm(c.text.splitlines()[-1]); w=1.0
    if f=='postgraduate':
        if not re.search(r'\b(?:sau dai hoc|thac si|tien si|cao hoc|postgraduate)\b',p):return 0.0
        if re.search(r'\b(?:tuyen sinh|chuong trinh dao tao)\b',p):w*=1.8
    if f=='tuition' and re.search(r'\b(?:dinh muc|muc thu|quy dinh|dieu chinh)\b',p):w*=2.1
    if f=='scholarship':
        if re.search(r'\b(?:hoc bong|kkht)\b',p):w*=1.6
        n=norm(q)
        # Default Advisor audience is university students, not school pupils.
        if not re.search(r'\b(?:thpt|hoc sinh|pho thong)\b',n) and re.search(r'\b(?:hoc sinh truong|thpt chuyen|doi tuong hoc sinh khac)\b',h):return 0.0
        if re.search(r'\b(?:kkht|khuyen khich hoc tap)\b',n) and re.search(r'\b(?:hoc bong tai tro|chuong iii)\b',h) and not re.search(r'\b(?:tai tro|so sanh.*tai tro)\b',n):return 0.0
    if f=='admissions':
        n=norm(q)
        # Do not transfer requirements of a named special programme to all applicants.
        for special in ('uom tao tai nam','tai nang','chat luong cao','lien ket quoc te','sau dai hoc'):
            if special in p and special not in n:return 0.0
    if degree=='dai hoc' and re.search(r'\b(?:sau dai hoc|thac si|tien si|cao hoc)\b',h) and not re.search(r'\bbac dai hoc\b',h):return 0.0
    if degree in ('thac si','tien si') and degree_label(c.heading) not in (None,degree):return 0.0
    if role=='structure' and f=='curriculum':
        if re.search(r'\b(?:tom tat|khoi kien thuc|khung chuong trinh|yeu cau chuong trinh|nhom hoc phan)\b',h+' '+body):w*=3.5
        if re.search(r'\b(?:tong so tin chi|tong tin chi|tong cong|tong so)\b',body):w*=2.0
        if re.search(r'\b(?:ma tran|tuyen sinh|peo|plo|muc tieu dao tao|huong dan thuc hien)\b',h) and not re.search(r'\b(?:tom tat|khoi kien thuc|khung chuong trinh)\b',h):w*=.20
        if kind=='table_group':w*=1.5
        if kind in ('table_row','table_group') and re.search(r'\b(?:tom tat (?:chuong trinh|yeu cau)|khung chuong trinh)\b',h) and re.search(r'\b(?:tong cong|tong so tin chi|tong|khoi kien thuc)\b',body):w*=2.4
        if re.search(r'\b(?:hoc ky|ke hoach hoc tap)\b',h) and not re.search(r'\b(?:hoc ky|ke hoach hoc tap)\b',norm(q)):w*=.2
    if role=='criteria':
        if re.search(r'\b(?:tieu chi|dieu kien|doi tuong)\b',h):w*=2.4
        if re.search(r'\b(?:trinh tu|quy trinh|nguon hoc bong|muc dich)\b',h) and not re.search(r'\b(?:tieu chi|dieu kien|doi tuong)\b',h):w*=.5
    if role=='value' and f=='tuition' and kind in ('table_row','table_group'):w*=2.0
    return w

def scope_filter(q,program_map,prepared=None):
    n=norm(q);cy=cohort_request(q)
    wanted, (curr,cohorts,searchq)=prepared if prepared is not None else prepare_scope(q)
    ys,academic=periods(searchq)
    restrict_cohort=not curr and cy is not None and cy not in range(2022,2026) and re.search(r'\b(?:quy che|quy dinh dao tao|tot nghiep|hoc vu|bao luu|hoc lai|cai thien)\b',n) and not re.search(r'\b(?:hoc phi|hoc bong|tuyen sinh)\b',n)
    f='curriculum' if curr else retrieval_family(q)
    families={'scholarship':('hoc bong','kkht','scholarship'),'tuition':('hoc phi','tuition'),'research':('nckh','nghien cuu','research'),'postgraduate':('sau dai hoc','thac si','tien si','postgraduate'),'calendar':('ke hoach hoc tap','calendar','lich hoc'),'admissions':('tuyen sinh','diem chuan','diem trung tuyen','admission','nhap hoc','xet tuyen','minh chung')}
    if f=='calendar' and not re.search(r'\b(?:lich|ke hoach|moc|bat dau|ket thuc|hoc ky|hoc ki|ky phu|ky he|ky chinh)\b',n):f=None
    allowed=list(families.get(f,()))
    if allowed:
        for other,keys in families.items():
            if other!=f and not (f=='postgraduate' and other=='admissions') and any(re.search(r'\b'+re.escape(k)+r'\b',n) for k in keys):allowed.extend(keys)
    instruments=[re.compile(r'(?<!\d)'+x+r'(?!\d)') for x in re.findall(r'\b(?:qd|quyet dinh|thong tu) (\d+)\b',n)]
    paths={};labels={}
    def accept(c):
        key=(c.path,c.years,c.cohort_from,c.cohort_to)
        if key not in paths:
            pid=program_map.get(c.path,'');pid='mmtttdl' if pid=='mmtthdl' else pid
            paths[key]=not ((curr and (pid not in wanted or (cohorts and not any(cohort_candidate(c,y) for y in cohorts)))) or (ys and not matches_period(c,ys,academic)) or (restrict_cohort and (not c.years or min(c.years)!=cy)))
        if not paths[key]:return False
        hk=(c.path,c.heading)
        if hk not in labels:
            label=pathlabel(c.path)+' '+norm(c.heading)
            wrong_pg=f in ('scholarship','tuition','admissions') and not re.search(r'\b(?:sau dai hoc|thac si|tien si|cao hoc)\b',n) and bool(re.search(r'\b(?:sau dai hoc|thac si|tien si|cao hoc)\b',pathlabel(c.path)))
            labels[hk]=not wrong_pg and not re.search(r'(?<!\d)3626(?!\d)',label) and (not allowed or any(x in label for x in allowed))
        if not labels[hk]:return False
        return not instruments or all(p.search(c.heading+' '+c.path+' '+c.text) for p in instruments)
    return accept

def scope(c,q,program_map):
    return scope_filter(q,program_map)(c)

class Corpus:
    def __init__(self,library,ix):
        self.ix=ix;self.root=ix.root;self.rows=[];self.types=[];self.postings=defaultdict(dict);self.lengths=[];self.bodywords=[];self.headwords=[];self.content_pairs=[];self.report=[];self.aliases=defaultdict(set);self.canon={};self.docids={};self.historical={};start=time.monotonic()
        holds=fresh_ledger(self.root);base={}
        for c in ix.chunks:
            if c.path!=TEXT and c.path not in base:base[c.path]=c
        catalog=self.root/'data/raw/uet/curricula/catalog.json';cat={r['content_path']:r for r in json.loads(catalog.read_text(encoding='utf-8-sig')).get('records',[]) if r.get('content_path')} if catalog.is_file() else {}
        from advisor_curriculum_supplement import records as supplemental_records
        cat.update({r['content_path']:r for r in supplemental_records(self.root)})
        # Track aliases even when a deduplicated or held file produced no chunk.
        for row in ix.inventory:
            rel=row['path'];p=(self.root/rel).resolve()
            try:
                p.relative_to(self.root);raw=p.read_bytes();canonical=hashlib.sha256(raw.decode('utf-8-sig').replace('\r\n','\n').encode()).hexdigest()
                self.aliases[canonical].add(rel);self.canon[rel]=(canonical,hashlib.sha256(raw).hexdigest());self.docids[rel]=cat.get(rel,{}).get('doc_id','') or (base[rel].doc_id if rel in base else '')
            except (OSError,ValueError,UnicodeError):continue
        blocked=self.blocked(holds)
        historical_seen=set()
        for row in ix.inventory:
            rel=row['path'];r={'path':rel,'sha256':row.get('sha256'),'status':row['status'],'units':0,'table_rows':0,'unresolved_table_rows':0,'skipped_units':0,'long_prose_units':0}
            self.report.append(r)
            if rel==TEXT:r['access']='separate_pinned_articles';continue
            c=base.get(rel)
            if rel in blocked or row['status']=='held':
                h=self.historical_record(rel,holds)
                if not h or self.canon[rel][0] in historical_seen:r['access']='held';continue
                # Only exact-byte historical holds from official domains; no changes
                # to the research Index, approval ledger, or private record tools.
                canonical,sha=self.canon[rel]
                cy=tuple(sorted(set(map(int,re.findall(r'(?<!\d)20(?:[12]\d)(?!\d)',Path(rel).stem)))))
                if not cy:r['access']='held';continue
                c=Chunk(rel,sha,'','', 'historical_reference',cy,h['doc_id'],h['evidence_reference'])
                self.historical[rel]=h.copy();historical_seen.add(canonical)
            if rel in library._catalog_exclusions or row.get('sha256') in library._catalog_exclusions or self.docids.get(rel) in library._catalog_exclusions:
                r['access']='owner_excluded';continue
            if not c:
                if row['status']=='metadata_only':r['access']='metadata_only'
                elif rel in self.canon and len(self.aliases[self.canon[rel][0]])>1:
                    r['access']='duplicate_or_alias';r['alias_candidates']=sorted(self.aliases[self.canon[rel][0]]-{rel})
                else:r['access']='no_indexed_source_content'
                continue
            if library.omitted(c):r['access']='owner_excluded_or_duplicate';continue
            if PRIVATE_DOC.search(pathlabel(rel)) or not self.valid_chunk(c,holds):r['access']='private_or_unverified_bytes';continue
            expected=cat.get(rel,{}).get('content_sha256')
            if expected and expected not in self.canon.get(rel,()):r['access']='catalog_hash_mismatch';continue
            raw=(self.root/rel).read_text(encoding='utf-8-sig')
            # Front matter is never model evidence; include publisher/instrument
            # text from the first bounded lines only as an indexing label.
            title=next((cleaned(x).strip('# ') for x in raw.splitlines() if re.match(r'^#\s+',x)),Path(rel).stem)
            for head,text,kind in sections(raw):
                if kind=='unresolved_table':r['unresolved_table_rows']+=1;continue
                if kind=='unsafe':r['skipped_units']+=1;continue
                if not meaningful(text) or PRIVATE_DOC.search(norm(head)):r['skipped_units']+=1;continue
                # headings may help overview retrieval; short headings get a
                # separate label but cannot become fabricated facts.
                label=' — '.join(dict.fromkeys(x for x in (title,head) if x))
                if len(label)>350:label=label[:100]+' — '+label[-245:]
                edition_years=tuple(sorted(set(map(int,re.findall(r'(?<!\d)20(?:[12]\d)(?!\d)',Path(rel).stem))))) if '/curricula/' in rel else c.years
                chunk=replace(c,text=text,heading=label,years=edition_years or c.years,status='historical_reference' if rel in self.historical else ('review_pending' if row['status']=='review_pending' else 'unreviewed'),temporal_verified=False)
                i=len(self.rows);self.rows.append(chunk);self.types.append(kind)
                body_text=text.splitlines()[-1] if kind=='table_row' else text
                bw=terms(body_text);hw=terms(label+' '+pathlabel(rel)+((' '+text.splitlines()[0]) if kind=='table_row' else ''));self.bodywords.append(bw);self.headwords.append(hw)
                self.content_pairs.append(phrases(body_text))
                tf=Counter(re.findall(r'[a-z0-9]+',norm(body_text)));self.lengths.append(sum(tf[w] for w in bw) or 1)
                for w in bw|hw:self.postings[w][i]=min(4,tf[w])+(.8 if w in hw else 0)
                r['units']+=1;r['table_rows']+=kind=='table_row';r['long_prose_units']+=kind=='long_prose'
            r['access']=('historical_reference' if rel in self.historical else 'structured_reference') if r['units'] else 'no_safe_structured_unit'
        self.avg=sum(self.lengths)/max(1,len(self.lengths)) or 1;self.build_ms=round((time.monotonic()-start)*1000,2)
    def matching_holds(self,rel,holds):
        canon,sha=self.canon.get(rel,('',''))
        aliases=self.aliases.get(canon,set())
        alias_hashes={x for path in aliases for x in self.canon.get(path,())}
        ids={self.docids.get(path) for path in aliases}-{None,''}
        return [h for h in holds if h.get('content_sha256') in alias_hashes or h.get('doc_id') in ids or h.get('source_path') in aliases or h.get('content_path') in aliases]
    def historical_record(self,rel,holds):
        matches=self.matching_holds(rel,holds)
        if not matches or not all(str(h.get('reason','')).startswith('historical_hold:') and re.fullmatch(r'https://(?:[a-z0-9-]+\.)*(?:uet\.edu\.vn|vnu\.edu\.vn)(?:/[^\s<>]*)?',str(h.get('evidence_reference','')),re.I) for h in matches):return None
        # Approval applies only to the exact original bytes or canonical newline
        # equivalent, not arbitrary modified files with the same path or doc ID.
        return next((h for h in matches if h['content_sha256'] in self.canon.get(rel,())),None)
    def valid_chunk(self,c,holds):
        if c.status!='historical_reference':return verified_bytes(self.ix,c,holds)
        try:
            if self.historical_record(c.path,holds)!=self.historical.get(c.path) or not self.historical.get(c.path):return False
            p=(self.root/c.path).resolve();p.relative_to(self.root)
            return hashlib.sha256(p.read_bytes()).hexdigest()==c.sha
        except (OSError,ValueError):return False
    def blocked(self,holds):
        paths=set()
        for rel in self.canon:
            if self.matching_holds(rel,holds):paths.add(rel)
        return paths
    def search(self,library,q,limit=8):
        start=time.monotonic();base,extra=query_words(q);wanted=base|extra
        if not base:return [],{'candidate_count':0,'retrieval_ms':0}
        scores=defaultdict(float);n=len(self.rows)
        for w in wanted:
            post=self.postings.get(w,{})
            weight=math.log(1+(n-len(post)+.5)/(len(post)+.5))*(1 if w in base else .45)
            for i,tf in post.items():scores[i]+=weight*tf*2.2/(tf+1.2*(.25+.75*self.lengths[i]/self.avg))
        holds=fresh_ledger(self.root);blocked=self.blocked(holds);ordered=[];codes=CODE.findall(norm(q))
        prepared=prepare_scope(q);accept=scope_filter(q,library.program_map,prepared);omissions={}
        query_pairs=phrases(q);nq=norm(q);deg={x for x in ('thac si','tien si') if re.search(r'\b'+x+r'\b',nq)}
        f=retrieval_family(q);role=document_role(q);degree=requested_degree(q)
        want_degree=degree if degree in ('thac si','tien si') and f=='postgraduate' else None
        qprograms=prepared[0];exact_program=bool(qprograms and not prepared[1][0])
        explicit_years,_=periods(prepared[1][2])
        for i,score in scores.items():
            c=self.rows[i];bw=self.bodywords[i];hw=self.headwords[i]
            if (c.path in blocked and c.status!='historical_reference') or self.types[i]=='heading' or (self.types[i]=='table_group' and not re.search(r'\d',c.text.splitlines()[-1].split('|',2)[-1])):continue
            if c.status=='historical_reference' and not (explicit_years and set(c.years)&explicit_years):continue
            key=(c.path,c.sha,c.doc_id)
            if key not in omissions:omissions[key]=library.omitted(c)
            if omissions[key] or not accept(c):continue
            actual_degree=degree_label(c.heading)
            if want_degree and actual_degree and actual_degree!=want_degree:continue
            if len(wanted&(bw|hw))<min(2,len(base)) or (not wanted&bw and self.types[i] not in ('table_row','table_group')):continue
            if codes and not all(x in norm(c.text) for x in codes):continue
            score*=1+.65*len(base&bw)/len(base)+.15*len(base&hw)/len(base)+.3*min(5,len(query_pairs&self.content_pairs[i]))
            # Heading matches alone are weak; exact question phrases in the actual row/body are stronger.
            body_pairs=self.content_pairs[i]
            score*=1+.55*min(4,len(query_pairs&body_pairs))
            if want_degree and actual_degree==want_degree:score*=2.2
            if prepared[1][0] and prepared[1][1]:
                exact_start=c.cohort_from if c.cohort_from is not None else (min(c.years) if c.years else None)
                if exact_start in prepared[1][1]:score*=2.0
            if exact_program and self.types[i]=='table_row':
                # For program-specific tables, a named *different* program row
                # cannot supply a value for the requested one.
                row_programs=programs(c.text.splitlines()[-1])
                if row_programs and not row_programs&qprograms:continue
                if row_programs&qprograms:score*=2.5
            sw=source_weight(q,c,self.types[i],f,role,degree)
            if not sw:continue
            ordered.append((score*sw,i))
        curr,cohorts,searchq=prepared[1]
        if curr and cohorts:
            # A start-year label is not proof of effective dates. Prefer exact
            # editions for each requested cohort and document role, only use
            # an older 'onward' file where that role has no exact edition.
            def edition_key(c):
                p=pathlabel(c.path);pid=library.program_map.get(c.path,'')
                role=next((r for r in ('chuan dau ra','noi dung','gioi thieu','huong dan') if r in p),'combined')
                return pid,role
            def start_year(c):return c.cohort_from if c.cohort_from is not None else (min(c.years) if c.years else None)
            exact={(edition_key(self.rows[i]),start_year(self.rows[i])) for _,i in ordered if start_year(self.rows[i]) in cohorts}
            ordered=[(v,i) for v,i in ordered if any(cohort_candidate(self.rows[i],y) and (start_year(self.rows[i])==y or (edition_key(self.rows[i]),y) not in exact) for y in cohorts)]
        ordered.sort(key=lambda x:(-x[0],x[1]));selected=[];checks={};counts=Counter();seen=set();size=0
        def add(i):
            nonlocal size
            c=self.rows[i];key=(c.path,c.sha,c.doc_id)
            if len(selected)>=limit or counts[c.path]>=(8 if role=='structure' else 5 if role=='criteria' or f=='calendar' else 3) or (c.path,c.text) in seen or size+len(c.text)>6000:return False
            if key not in checks:checks[key]=self.valid_chunk(c,holds)
            if not checks[key]:return False
            selected.append(c);counts[c.path]+=1;seen.add((c.path,c.text));size+=len(c.text);return True
        curr,cohorts,searchq=prepared[1]
        ys,academic=periods(searchq)
        if curr and cohorts:
            for y in sorted(cohorts):
                for _,i in sorted(ordered,key=lambda x:start_year(self.rows[x[1]])!=y):
                    if cohort_candidate(self.rows[i],y) and add(i):break
        if not ys and re.search(r'\b(?:qua cac nam|qua tung nam|theo thoi gian)\b',norm(q)):
            ys={min(self.rows[i].years) for _,i in ordered if self.rows[i].years and self.rows[i].cohort_from is None}
        if len(ys)>1:
            for y in sorted(ys):
                for _,i in ordered:
                    if matches_period(self.rows[i],{y},False) and add(i):break
        # First select a document, then fill with its high-ranked sections.
        # Competing documents are still eligible; comparison years are reserved above.
        best_by_path={}
        for score,i in ordered:best_by_path.setdefault(self.rows[i].path,score)
        peak=0.0
        if ordered:
            peak=ordered[0][0]
            ordered.sort(key=lambda x:-(x[0]+.35*best_by_path[self.rows[x[1]].path]))
        for score,i in ordered:
            if score<peak*.30:continue
            add(i)
            if len(selected)>=limit:break
        return selected,{'candidate_count':len(ordered),'selected_count':len(selected),'retrieval_ms':round((time.monotonic()-start)*1000,2),'indexed_units':len(self.rows),'requested_years':sorted(ys),'requested_cohorts':sorted(cohorts),'selected_archive_years':sorted({min(c.years) for c in selected if c.years})}
    def inventory(self):
        raw=[p for p in (self.root/'data/raw/uet').rglob('*') if p.is_file()]
        return {'schema':'chronoreg-structured-public-corpus-v1','scope':'local Markdown references; separate pinned QD3626 articles; no PDF OCR or legal approval','files':self.report,'access_counts':dict(Counter(r['access'] for r in self.report)),'structured_units':len(self.rows),'table_rows':sum(x=='table_row' for x in self.types),'unresolved_table_rows':sum(r['unresolved_table_rows'] for r in self.report),'raw_extension_counts':dict(Counter(p.suffix.lower() or '(none)' for p in raw)), 'non_markdown_inventory':[p.relative_to(self.root).as_posix() for p in sorted(raw) if p.suffix.lower()!='.md'], 'additional_curated_inventory':[p.relative_to(self.root).as_posix() for p in sorted((self.root/'data/advisor_sources').rglob('*')) if p.is_file()],'index_build_ms':self.build_ms,'index_errors':self.ix.errors,'semantic_accuracy_verified':False}

def get(library):
    with library.lock:
        ix=library.get();cached=getattr(library,'_structured_corpus',None)
        if cached is None or cached.ix is not ix:cached=library._structured_corpus=Corpus(library,ix)
        return cached
