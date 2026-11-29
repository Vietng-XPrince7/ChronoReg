"""Local conservative rendering of verified structured evidence, never answer bank.
No model-generated factual statements for table/whole-clause references.
Completeness and applicability are not certified by byte provenance.
"""
import re
from quality import norm
from advisor_quality_gate import clean_answer
from advisor_structured_corpus import cells, terms, retrieval_family, document_role, identifier
from advisor_source_precision import programs
from quality_routes import response


def supported_span(answer,p):
    # Normalization only folds whitespace and punctuation around a contiguous
    # source span. Never remove negation, numbers, or internal word order.
    def fold(v):return re.sub(r'\s+',' ',clean_answer(v)).strip(' .;:\n').casefold()
    a=fold(answer);t=fold(p.text)
    if not a or a not in t:return False
    # Require full sentence/paragraph boundaries, not a subphrase that strips
    # the subject, negation, exception, or a condition from its sentence.
    for m in re.finditer(re.escape(a),t):
        before=t[:m.start()].rstrip();after=t[m.end():].lstrip()
        if (not before or before[-1] in '.!?') and (not after or after[0] in '.!?'):return True
    return a==t


def mapped_row(p):
    lines=p.text.splitlines()
    if len(lines)<2:return None
    if len(lines)>2:
        # Auxiliary headers are safe only for a credit-summary row whose
        # other numeric columns are blank. No inferred hour or prerequisite mapping.
        h=cells(lines[0]);v=cells(lines[-1])
        if not h or not v or len(h)!=len(v):return None
        credit=[i for i,x in enumerate(h) if re.search(r'\b(?:tin chi|so tc)\b',norm(x).replace(' / ',' '))]
        if len(credit)!=1 or not re.fullmatch(r'\d{1,3}',v[credit[0]]):return None
        if not re.search(r'\b(?:khoi kien thuc|nhom hoc phan|tong cong|tong so tin chi|bat buoc|tu chon)\b',norm(' '.join(v))):return None
        if any(x and re.search(r'\d',x) and i!=credit[0] and norm(h[i]) not in ('stt','tt') for i,x in enumerate(v)):return None
        if any(re.search(r'\b(?:tin chi|so tc)\b',norm(x).replace(' / ',' ')) for x in lines[1:-1]):return None
    heads=cells(lines[0]);values=cells(lines[-1])
    if not heads or not values or len(heads)!=len(values):return None
    if any(v and not h for h,v in zip(heads,values)):return None
    pairs=[(h,v) for h,v in zip(heads,values) if h and v and norm(h) not in ('stt','tt')]
    if len(pairs)<2 or len({norm(h) for h,v in pairs})!=len(pairs):return None
    if not any(re.search(r'\d',v) for h,v in pairs):return None
    out='; '.join(h+': '+v for h,v in pairs)
    if identifier(out) or re.search(r'[<>]|https?://',out):return None
    return out


def curriculum_summary(library,q,items):
    """Read the actual explicit summary for each retrieved curriculum edition.
    Do not sum course rows or treat semester totals as programme totals.
    """
    from dataclasses import replace
    from advisor_structured_corpus import get,scope_filter
    n=norm(q)
    if library is None or re.search(r'\b(?:hoc ky|hoc phan bat buoc|hoc phan tu chon|nhom hoc phan|mon hoc|tien quyet|cpa|gpa)\b',n):return []
    seeds={p.path:p for p in items if p.chunk and '/curricula/' in p.path}
    if not seeds:return []
    found=[]
    with library.lock:
        corpus=get(library);accept=scope_filter(q,library.program_map)
        for c in corpus.rows:
            if c.path not in seeds or not accept(c) or library.omitted(c):continue
            head=norm(c.heading)
            if not re.search(r'\b(?:tom tat (?:chuong trinh|yeu cau)|khung chuong trinh)\b',head) or re.search(r'\bhoc ky\b',head):continue
            ls=c.text.splitlines();h=cells(ls[0]) if ls else None;v=cells(ls[-1]) if ls else None
            if not h or not v or len(h)!=len(v):continue
            credits=[i for i,x in enumerate(h) if re.search(r'\b(?:tin chi|so tc)\b',norm(x).replace(' / ',' '))]
            if len(credits)!=1 or not re.fullmatch(r'\d{1,3}',v[credits[0]]):continue
            marker=v[0].strip(); labels=[x for i,x in enumerate(v) if x and i!=credits[0] and i!=0]
            if len(labels)!=1:continue
            label=norm(labels[0]);is_total=bool(re.fullmatch(r'tong(?: cong| so(?: tin chi)?| tin chi)?',label))
            if not is_total and not (re.fullmatch(r'[IVXL]+',marker) and re.search(r'\bkhoi kien thuc\b',label.replace(' / ',' '))):continue
            ep=replace(seeds[c.path],title=c.heading+' [nhãn năm: '+', '.join(map(str,c.years))+']',text=c.text,chunk=c)
            row=mapped_row(ep)
            if row:found.append((ep,row,is_total,label,v[credits[0]],'tom tat' in head))
    # Prefer explicitly summarized rows, using full framework only where a label
    # is missing; if values differ, show both instead of inventing a reconciliation.
    found.sort(key=lambda x:(x[0].path,not x[2],not x[5]))
    result=[];seen=set()
    for p,row,total,label,value,summary in found:
        key=(p.path,'tong' if total else label.replace(' / ',' '),value)
        if key in seen:continue
        seen.add(key);result.append((p,row))
    # Bound output for broad, unspecified requests. Do not cut silently.
    return result if len(result)<=24 else []


def compact_curriculum_table(picked):
    """Only compare explicit summary rows under the same label, with one source
    document per edition. Preserve distinct values if they conflict (fallback).
    """
    byyear={};labels={};values={};refs={}
    for i,(p,t) in enumerate(picked,1):
        if not p.chunk or not p.chunk.years:return None
        y=min(p.chunk.years);byyear.setdefault(y,set()).add(p.path)
        ls=p.text.splitlines();h=cells(ls[0]);v=cells(ls[-1])
        if not h or not v or len(h)!=len(v):return None
        idx=[j for j,x in enumerate(h) if re.search(r'\b(?:tin chi|so tc)\b',norm(x).replace(' / ',' '))]
        if len(idx)!=1 or not re.fullmatch(r'\d{1,3}',v[idx[0]]):return None
        label=[x for j,x in enumerate(v) if j not in (0,idx[0]) and x]
        if len(label)!=1:return None
        label=label[0].replace(' / ',' ');key=norm(label)
        if re.fullmatch(r'tong(?: cong| so(?: tin chi)?| tin chi)?',key):key='tong';label='Tổng tín chỉ'
        if key!='tong' and not re.fullmatch(r'[IVXL]+',v[0]):return None
        if (key,y) in values and values[key,y]!=v[idx[0]]:return None
        labels.setdefault(key,label);values[key,y]=v[idx[0]];refs.setdefault((key,y),i)
    if not labels or any(len(paths)!=1 for paths in byyear.values()):return None
    ys=sorted(byyear);out=['| Khối kiến thức | '+' | '.join('Bản lưu '+str(y) for y in ys)+' |','|---|'+'---:|'*len(ys)]
    for key in sorted(labels,key=lambda k:k!='tong'):
        out.append('| '+labels[key]+' | '+' | '.join(values[key,y]+' ['+str(refs[key,y])+']' if (key,y) in values else 'Chưa xác minh' for y in ys)+' |')
    return '\n'.join(out)

def direct_reference(library,q,items,diag):
    from advisor_grounded_answer import article_match, still_valid
    n=norm(q); f=retrieval_family(q);role=document_role(q)
    if re.search(r'\b(?:neu|gia su|cpa|gpa|tinh giup|co duoc|du dieu kien|tai sao|vi sao)\b',n):return None
    picked=[];kind=None
    # Full clause groups only for a clearly identified article and a general
    # reference request; never assert a personal eligibility decision.
    a=article_match(q,items)
    if a is not None and all(p.article==a for p in items) and re.search(r'\b(?:dieu kien|quy dinh|yeu cau|truong hop|thu tuc|the nao)\b',n):
        picked=[(p,clean_answer(p.text)) for p in items];kind='article_reference'
    elif f in ('tuition','curriculum') and role in ('structure','value'):
        # Only use complete header-row pairs. Never infer blank cells, row sums,
        # applicable rate, or missing units. Keep one explicit source per row.
        wanted=programs(q)
        if f=='curriculum' and role=='structure':
            summary=curriculum_summary(library,q,items)
            if summary:return render_picked(library,q,summary,diag,'curriculum_summary')
        for p in items:
            row=mapped_row(p)
            if not row or p.article is not None:continue
            if f=='tuition' and wanted and not (programs(row)&wanted):continue
            if f=='curriculum' and role=='structure' and not re.search(r'\b(?:khoi kien thuc|tong so|tong cong|tong tin chi|tong|tom tat|yeu cau chuong trinh)\b',norm(row)):continue
            if f=='curriculum' and role=='structure' and re.search(r'\bhoc ky\b',norm(p.title)) and 'hoc ky' not in n:continue
            picked.append((p,row))
        if picked:kind='table_reference'
    if not picked:return None
    return render_picked(library,q,picked,diag,kind)


def render_picked(library,q,picked,diag,kind):
    from advisor_grounded_answer import still_valid
    from advisor_structured_corpus import curriculum_scope,periods
    if not picked:return None
    if not still_valid(library,[p for p,_ in picked],q):diag['outcome']='source_changed_or_held';return None
    lines=['Các nội dung đối chiếu được trong tài liệu lưu trữ (chưa xác nhận đầy đủ mọi điều kiện áp dụng):']
    table=compact_curriculum_table(picked) if kind=='curriculum_summary' else None
    if table:lines.append(table)
    elif kind=='article_reference':
        for i,(p,t) in enumerate(picked,1):lines.append(f'**{p.title}:**\n\n{t} [{i}]')
    else:
        for i,(p,t) in enumerate(picked,1):
            edition=', '.join(map(str,p.chunk.years)) if p.chunk and p.chunk.years else '2022' if p.article is not None else ''
            label=f'**Bản lưu {edition}:** ' if edition else ''
            lines.append(f'- {label}{t} [{i}]')
    _,cohorts,searchq=curriculum_scope(q);years,_=periods(searchq)
    requested=cohorts or years
    if len(requested)>1:
        present={min(p.chunk.years) for p,t in picked if p.chunk and p.chunk.years}
        missing=requested-present
        if missing:lines.append('Chưa có phần đối chiếu đủ căn cứ cho '+', '.join(map(str,sorted(missing)))+'.')
        else:lines.append('Các bản lưu được trình bày riêng; chưa xác minh rằng mọi giá trị và điều kiện có thể so sánh trực tiếp.')
    lines.append('**Căn cứ:** '+'; '.join(f'[{i}] {p.title}' for i,(p,t) in enumerate(picked,1))+'.')
    if kind in ('table_reference','selected_reference','curriculum_summary'):lines.append('Các nội dung trên là phần nguồn đọc được, chưa xác nhận đủ mọi mục của câu hỏi. Không suy diễn ô trống hoặc điều kiện chưa rõ.')
    if any(p.status=='historical_reference' for p,t in picked):lines.append('Có bản lịch sử: không dùng mức gốc thay cho mức đã điều chỉnh.')
    if any(p.article is not None for p,t in picked):lines.append('Đối chiếu QĐ 3626 năm 2022; cần xác nhận phạm vi áp dụng theo khóa.')
    sources=[{'source_path':p.path,'sha256':p.sha,'source_url':p.url,'review_status':p.status} for p,t in picked]
    r=response('\n\n'.join(lines),'structured_public_reference',['structured_evidence_render'],sources)
    diag['outcome']='structured_reference_partial';diag['reference_kind']=kind
    r['metadata'].update(engine_mode='ADVISOR_EVIDENCE',inference_source='deterministic_structured_reference',reference_only=True,quality_qualified=False,semantic_verified=False,answer_completeness='not_verified',grounded_retrieval=dict(diag),advisor_evidence='\n\n'.join(p.title+' — '+p.text for p,t in picked))
    return r,{'kind':'grounded_public','question':q[:700]}
