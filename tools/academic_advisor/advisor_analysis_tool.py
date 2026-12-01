"""Read-only typed analytics. Local model plans, Python evaluates, never SQL/code.
The planner sees only the question. It cannot select an identity or invent values.
"""
import json,re,statistics,operator,urllib.request
import advisor_class_roster as C
import advisor_roster_entities as E
from quality_routes import response
from advisor_query_language import normalize,fold
from advisor_interactive_budget import limit_timeout
FIELDS=tuple(C.LABEL)

def analysis_metrics(q):
    n=C.norm(normalize(q))
    fields=set(C.metrics(n))
    # Debt is a recorded credit field, not a count of failed modules.
    if C.has(n,r'no mon|mon no|no hoc phan|no tin chi|tin chi no|no nhieu tin chi|no it tin chi|no (?:nhieu|it) (?:tin chi|tc) nhat|no (?:nhieu|it) nhat|tin chi chua qua|tin chi chua dat|tin chi chua hoan thanh'):
        fields.add('owed_credits')
    # GPA and CPA are different labels, even where underlying values coincide.
    if 'cpa' in fields and C.has(n,r'diem trung binh tich luy') and not C.has(n,r'gpa|diem tong ket|hoc luc|dtb|diem tb'):
        fields.discard('gpa_semester')
    return fields

def active_group(n, prior, roster):
    # Explicit class scope or a collective request for the active roster. No
    # implicit switch from a single student, other institution or historical period.
    if C.has(n,r'toan truong|ngoai lop|lop khac|truong khac|cac lop|khoa khac|truong ban|toan khoa') or re.search(r'\b20\d{2}\b|\blop k\d{2}\b',n):return False
    if C.has(n,C.CLASS+'|'+C.TABLE_SCOPE+'|cua lop|cho lop|lop la|lop bao nhieu|drl lop|cpa lop|gpa lop'):
        return True
    if C.has(n,'lop'):return False  # an unrecognized explicit class name is not the active class
    if prior and (prior.get('kind')!='class_roster_scope' or prior.get('scope')!=C.signature(roster)):return False
    if prior.get('mssv') or prior.get('candidate_ids'):return False
    return C.has(n,r'nhung em|nhung ban|cac em|cac ban|bao nhieu em|bao nhieu ban|may em|may ban|sinh vien nao|em nao|ban nao|thong ke so (?:ban|em|sinh vien)|so (?:ban|em|sinh vien) co') and not C.has(n,r'tuyen sinh|quy che|quy dinh|thu tuc')

OPS={'lt':operator.lt,'le':operator.le,'eq':operator.eq,'ge':operator.ge,'gt':operator.gt}
AGGS=('mean','median','min','max','count','list','percentage')
COND={'type':'object','properties':{'field':{'type':'string','enum':list(FIELDS)},'op':{'type':'string','enum':list(OPS)},'value':{'type':'number'}},'required':['field','op','value'],'additionalProperties':False}
SCHEMA={'type':'object','properties':{'operation':{'type':'string','enum':[*AGGS,'unsupported']},'field':{'type':'string','enum':['none',*FIELDS]},'conditions':{'type':'array','items':COND,'maxItems':4},'join':{'type':'string','enum':['all','any']},'show_names':{'type':'boolean'}},'required':['operation','field','conditions','join','show_names'],'additionalProperties':False}

def plan(q):
    from semantic_planner import MODEL
    prompt=('Lập kế hoạch phân tích bảng sinh viên, chỉ JSON. Các cột: gpa_semester=GPA kỳ; cpa=CPA; drl=điểm rèn luyện; accumulated_credits=tín chỉ tích lũy; owed_credits=tín chỉ nợ. '
      'Chọn mean, median, min, max, count, list, percentage. field=none cho đếm/lọc/tỷ lệ; điều kiện có field/op/value, join all=VÀ, any=HOẶC. '
      'Chỉ dùng ngưỡng số có trong câu hỏi; riêng có nợ nghĩa là owed_credits gt 0. Không tự đặt ngưỡng thấp/cao/khá; không biết ngưỡng, nhiều kỳ, yêu cầu giải thích hoặc tư vấn, chọn unsupported. '
      'Không chọn người, không tạo dữ liệu. show_names=false nếu chỉ hỏi số lượng/tỷ lệ hoặc không muốn tên. Min/max có thể yêu cầu tên tất cả đồng hạng.')
    body={'model':MODEL,'stream':False,'think':False,'keep_alive':'10m','format':SCHEMA,'options':{'temperature':0,'num_ctx':4096,'num_predict':220},'messages':[{'role':'system','content':prompt},{'role':'user','content':q}]}
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**k):return None
    try:
        req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=limit_timeout(35)) as r:d=json.load(r)
        return json.loads(d['message']['content']) if d.get('done_reason')=='stop' else None
    except (OSError,ValueError,TypeError,KeyError):return None

def validate(p,q):
    if not isinstance(p,dict) or set(p)!=set(SCHEMA['required']) or p['operation'] not in AGGS or p['field'] not in ('none',*FIELDS) or p['join'] not in ('all','any') or type(p['show_names']) is not bool:return False
    conditions=p['conditions']; n=C.norm(q)
    if not isinstance(conditions,list) or len(conditions)>4:return False
    if p['operation'] in ('mean','median','min','max') and p['field']=='none':return False
    if p['operation'] in ('count','list','percentage') and p['field']!='none':return False
    # Detect mentioned metric labels, independent of the model. No invented threshold.
    nq=C.norm(normalize(q)); named=analysis_metrics(q)
    if p['field']!='none' and p['field'] not in named:return False
    nums={float(x.replace(',','.')) for x in re.findall(r'(?<!\w)\d+(?:[.,]\d+)?(?!\w)',q)}
    for c in conditions:
        if not isinstance(c,dict) or set(c)!=set(COND['required']) or c['field'] not in named or c['op'] not in OPS or C.number(c['value']) is None:return False
        k,v=c['field'],c['value'];maximum=4 if k in ('cpa','gpa_semester') else 100 if k=='drl' else 500
        if not 0<=v<=maximum:return False
        if v not in nums and not (k=='owed_credits' and v==0 and c['op']=='gt' and C.has(nq,r'no mon|mon no|no hoc phan|no tin chi|tin chi no')):return False
    # Do not silently drop a second requested metric or a condition.
    used={c['field'] for c in conditions}|({p['field']} if p['field']!='none' else set())
    if named-used:return False
    # Independently reject a model operation that contradicts an explicit operator.
    # Negative mentions of a metric operator (e.g. 'không phải trung bình') are not requests.
    opertext=re.sub(r'\b(?:khong phai|khong can|khong lay)\s+(?:trung binh|trung vi|cao nhat|thap nhat)', '',nq)
    wanted=[]
    for op,pattern in (('median','trung vi'),('mean','trung binh'),('max','cao nhat|nhieu nhat|lon nhat|nhieu (?:tin chi|tc) nhat'),('min','thap nhat|it nhat|nho nhat|it (?:tin chi|tc) nhat'),('percentage','ty le|ti le|phan tram')):
        if C.has(opertext,pattern):wanted.append(op)
    if '%' in q and 'percentage' not in wanted:wanted.append('percentage')
    if wanted and (len(set(wanted))!=1 or p['operation']!=wanted[0]):return False
    if p['operation'] in ('mean','median') and p['show_names']:return False
    # If a filter includes an explicit number, it must be associated with its
    # own field/comparator in the text, not another field or an unrelated number.
    for c in conditions:
        if c['field']=='owed_credits' and c['value']==0 and c['op']=='gt' and C.has(nq,r'no mon|mon no|no hoc phan|no tin chi|tin chi no'):continue
        fld=C.METRICS[c['field']];comparators={'lt':r'<(?![=])|duoi|thap hon','le':r'<=|≤|khong qua|toi da','eq':r'=(?!=)|bang','ge':r'>=|≥|it nhat|tu|toi thieu','gt':r'>(?![=])|tren|cao hon'}
        raw=fold(normalize(q))
        ok=False
        for m in re.finditer(r'\b(?:'+fld+r')\b\s*(?:ky|hoc ky|tich luy)?\s*(?:'+comparators[c['op']]+r')\s*(\d+(?:[.,]\d+)?)',raw):
            if float(m[1].replace(',','.'))==c['value']:ok=True
        if not ok:return False
    if p['operation']=='list' and not conditions:return False
    if C.has(nq,r'khong can ten|khong can danh sach|khong liet ke|chi dem|chi so luong') and p['show_names']:return False
    if len(conditions)>1 and C.has(nq,'hoac') and p['join']!='any':return False
    if len(conditions)>1 and not C.has(nq,'hoac') and p['join']!='all':return False
    return True

def execute(p,rows):
    # SQL-like three-valued logic: missing fields are never counted as zero or safe.
    selected=[];unknown=[]; cond=p['conditions']
    for s in rows:
        vals=[None if C.field(s,c['field']) is None else OPS[c['op']](C.field(s,c['field']),c['value']) for c in cond]
        state=(True if True in vals else None if None in vals else False) if cond and p['join']=='any' else (False if False in vals else None if None in vals else True)
        if state is True:selected.append(s)
        elif state is None:unknown.append(s)
    k=p['field'];op=p['operation'];good=[s for s in selected if k=='none' or C.field(s,k) is not None]
    values=[C.field(s,k) for s in good] if k!='none' else []
    hits=good
    if op in ('mean','median','min','max'):
        if not values:return None,[],len(unknown)+len(selected)-len(good),len(good)
        value={'mean':statistics.mean,'median':statistics.median,'min':min,'max':max}[op](values)
        if op in ('min','max'):hits=[s for s in good if C.field(s,k)==value]
    elif op=='percentage':value=100*len(good)/len(rows) if rows else None
    else:value=len(good)
    return value,hits,len(unknown)+len(selected)-len(good),len(good)

def route(q,prior,explicit,roster,planner=plan):
    n=C.norm(q);rows=roster.get('students') or []
    # These are modifiers of an aggregate, not a conditional personal decision.
    # Strip only the exact semantic unit; all other clauses still face the gate.
    gate=re.sub(r'\bneu (?:co )?dong hang\b',' ',n)
    gate=re.sub(r'\b(?:neu )?(?:loai|bo qua|khong tinh) (?:cac |nhung )?(?:ban|em|sinh vien|ho so) (?:chua co|khong co|thieu) (?:drl|diem ren luyen|cpa|gpa|tin chi)\b',' ',gate)
    if not rows or explicit or E.resolve(q,rows)[0] or C.has(gate,C.BLOCK+'|'+C.DEFER+'|'+E.PUBLIC) or C.category(n) or C.get_course(n,roster):return None
    # Change only the presentation of a validated signed group filter. The
    # original conditions are retained; never count the entire class instead.
    old=prior or {}
    previous=old.get('analysis_plan');original=old.get('analysis_query')
    if old.get('kind')=='class_roster_scope' and old.get('scope')==C.signature(roster) and isinstance(original,str) and isinstance(previous,dict) and previous.get('conditions') and previous.get('operation') in ('count','list','percentage') and validate(previous,original):
        if not analysis_metrics(q) and not re.search(r'\d|[<>=≤≥]',q) and not C.has(n,r'ca lop|toan lop|tat ca|doi nhom|lop khac|dieu kien|them|bo dieu kien'):
            count_only=C.has(n,r'dem|so luong|bao nhieu|may em|may ban')
            ratio_only=C.has(n,r'ty le|ti le|phan tram') or '%' in q
            list_only=C.has(n,r'liet ke|danh sach|cho xem ten|xem ten|ten nhom') and not C.has(n,r'khong liet ke|khong can ten|khong hien ten')
            if sum((count_only,ratio_only,list_only))==1 and len(n.split())<=14:
                p={**previous,'operation':'percentage' if ratio_only else 'list' if list_only else 'count','show_names':list_only}
                r,ctx=render(p,rows,roster,original,plan_source='signed_filter_followup')
                ctx['analysis_plan']=previous  # preserve original validated filter and intent
                return r,ctx
    # An extrema result is a set of all tied rows, not just a scalar. Re-run
    # the signed plan on the same snapshot when asked about that set.
    if old.get('kind')=='class_roster_scope' and old.get('scope')==C.signature(roster) and isinstance(original,str) and isinstance(previous,dict) and previous.get('operation') in ('min','max') and validate(previous,original):
        if not analysis_metrics(q) and not re.search(r'\d|[<>=≤≥]',q) and len(n.split())<=14 and C.has(n,r'dong hang|dong muc|cung muc|bang muc|nhom do|nhung em do|nhung ban do') and C.has(n,r'bao nhieu|may em|may ban|dem|so luong') and not C.has(n,r'ca lop|toan lop|lop khac|them|bot|khong tinh|hoac'):
            value,hits,unknown,valid=execute(previous,rows)
            if value is not None:
                text=f'Có **{len(hits)}** sinh viên cùng mức {C.LABEL[previous["field"]]} {C.fmt(value)}. '
                text+=f'Đã đối chiếu {valid}/{len(rows)} hồ sơ có dữ liệu phù hợp; {unknown} hồ sơ chưa xác định.'
                r=response(text,'class_roster_typed_analysis',['class_roster','typed_analytics'],[],'CLASS_STATS')
                r['metadata'].update(inference_source='deterministic_class_roster',advisor_experience=True,roster_plan_source='signed_extrema_followup',roster_operation='count',class_roster_count=len(rows),class_scope=roster.get('class_short'))
                return r,dict(old)
    # Restrict operations to active roster; never infer a class from public policy.
    if not active_group(n,prior or {},roster):return None
    nn=C.norm(normalize(q)); ks=analysis_metrics(q)
    if not ks:return None
    nn2=re.sub(r'\b(?:khong phai|khong can|khong lay)\s+(?:trung binh|trung vi|cao nhat|thap nhat)', '',nn)
    aggregate=[op for op,pat in [('median','trung vi'),('mean','trung binh'),('min','thap nhat|it nhat|nho nhat|it (?:tin chi|tc) nhat'),('max','cao nhat|nhieu nhat|lon nhat|nhieu (?:tin chi|tc) nhat')] if C.has(nn2,pat)]
    count=C.has(nn2,r'bao nhieu (?:em|ban|sinh vien|hoc sinh)|may (?:em|ban|sinh vien)|dem|so luong|thong ke so (?:ban|em|sinh vien)|so (?:ban|em|sinh vien) co')
    ratio=C.has(nn2,r'ty le|ti le|phan tram') or '%' in q
    filt=C.has(nn2,r'loc|liet ke|nhung em|nhung ban|em nao|ban nao|sinh vien nao')
    # Do not replace a multi-condition or longitudinal question with an aggregate.
    if not (aggregate or count or ratio or filt):return None
    if C.has(nn2,r'qua cac ky|qua tung ky|tien bo|sa sut|tut diem|ky truoc|ky toi|nam ngoai|giai thich|tai sao|vi sao'):return None
    p=None
    # Removing missing values is the default mathematical definition, not an
    # additional predicate. Only strip that explicit phrase, not other filters.
    aggregate_text=re.sub(r'\b(?:neu )?(?:loai|bo qua|khong tinh) (?:cac |nhung )?(?:ban|em|sinh vien|ho so) (?:chua co|khong co|thieu) (?:drl|diem ren luyen|cpa|gpa|tin chi)\b',' ',nn2)
    aggregate_text=re.sub(r'\bneu (?:co )?dong hang\b',' ',aggregate_text)
    if len(ks)==1 and not re.search(r'\d|[<>=≤≥]',q) and not C.has(aggregate_text,r'loc|thoa|nhung|chi tinh|loai|neu|dong thoi|hoac|va') and (not C.has(aggregate_text,'khong tinh') or C.has(aggregate_text,r'khong tinh.*(?:chua co|thieu|khong co)')):
        if len(aggregate)==1 and not ratio and not count:
            p={'operation':aggregate[0],'field':next(iter(ks)),'conditions':[],'join':'all','show_names':aggregate[0] in ('min','max') and C.has(nn2,'ai|em nao|ban nao|dong hang')}
        elif not aggregate and (count or ratio) and ks=={'owed_credits'} and C.has(nn2,r'no mon|mon no|no hoc phan|no tin chi|tin chi no') and not C.has(nn2,r'khong no|het no|chua no|khong con no|no bao nhieu tin chi|khong.*no mon|khong.*no hoc phan|khong.*no tin chi'):
            p={'operation':'percentage' if ratio else 'count','field':'none','conditions':[{'field':'owed_credits','op':'gt','value':0}],'join':'all','show_names':False}
    # Missing qualitative thresholds are not zero and must not silently drop a predicate.
    vague=[k for k in ks if k!='owed_credits' and C.has(nn2,C.METRICS[k]+r'') and C.has(nn2,r'thap|cao|yeu|kha|gioi')]
    if p is None and (count or ratio or filt) and vague and not re.search(r'\d|[<>=≤≥]',q) and not aggregate:
        text='Cô muốn dùng ngưỡng nào cho '+', '.join(C.LABEL[k] for k in sorted(vague))+'? Em cần ngưỡng cụ thể để lọc đúng hồ sơ, không tự đặt mức cao/thấp.'
        if 'owed_credits' in ks:text+=' Cô nêu lại đầy đủ cả điều kiện điểm và tín chỉ nợ để em lọc đúng nhóm.'
        r=response(text,'class_roster_analysis_threshold',['class_roster','typed_analytics'],[],'CLASS_STATS')
        r['metadata'].update(inference_source='deterministic_class_roster',advisor_experience=True,class_scope=roster.get('class_short'),class_roster_count=len(rows),roster_operation='clarify_threshold')
        return r,{'kind':'class_roster_scope','scope':C.signature(roster),'topic':'typed_analysis_clarification'}
    if p is None and not aggregate and (count or ratio or filt) and not C.has(nn2,r'khong no|het no|khong con no|khong phai|ngoai tru|tru khi|khong tinh'):
        # Parse explicit field/comparator/value triples and the positive debt
        # predicate. Never infer thresholds or silently drop a requested field.
        raw=fold(normalize(q)); cond=[]
        patterns={'lt':r'duoi|thap hon','le':r'khong qua|toi da','eq':r'bang','ge':r'it nhat|tu|toi thieu','gt':r'tren|cao hon'}
        for k in sorted(ks):
            for op,pat in patterns.items():
                for m in re.finditer(r'\b(?:'+C.METRICS[k]+r')\b\s*(?:ky|hoc ky|tich luy)?\s*(?:'+pat+r')\s*(\d+(?:[.,]\d+)?)',raw):
                    cond.append({'field':k,'op':op,'value':float(m[1].replace(',','.'))})
        if 'owed_credits' in ks and not any(c['field']=='owed_credits' for c in cond) and C.has(nn2,r'no mon|mon no|no hoc phan|no tin chi|tin chi no'):
            cond.append({'field':'owed_credits','op':'gt','value':0})
        if cond and {c['field'] for c in cond}==ks and len(cond)==len(ks) and not (C.has(nn2,'hoac') and C.has(nn2,r'va|vua|dong thoi|ma van')) and (len(cond)==1 or C.has(nn2,r'va|vua|dong thoi|hoac|ma van')):
            trial={'operation':'percentage' if ratio else 'count' if count else 'list','field':'none','conditions':cond,'join':'any' if C.has(nn2,'hoac') else 'all','show_names':not (count or ratio) and not C.has(nn2,r'khong can ten|khong can danh sach|khong liet ke')}
            if validate(trial,q):p=trial
    source='direct_typed' if p is not None else 'local_slm_typed'
    p=p or planner(q)
    if not validate(p,q):return None
    return render(p,rows,roster,q,plan_source=source)

def render(p,rows,roster,q,plan_source):
    value,hits,unknown,valid=execute(p,rows);op=p['operation'];k=p['field']
    labels={'mean':'Trung bình','median':'Trung vị','min':'Thấp nhất','max':'Cao nhất','count':'Số hồ sơ thỏa điều kiện','list':'Số hồ sơ thỏa điều kiện','percentage':'Tỷ lệ trên toàn lớp'}
    text=f"{labels[op]}"+(f' của {C.LABEL[k]}' if k!='none' else '')+f': **{C.fmt(round(value,2)) if value is not None else "chưa có dữ liệu"}{"%" if op=="percentage" and value is not None else ""}**.'
    text+=f' Tổng {len(rows)} hồ sơ; {valid} hồ sơ phù hợp và có đủ chỉ số; {unknown} hồ sơ chưa thể xác định.'
    if op=='percentage':
        text+=f' Số hồ sơ xác định thỏa điều kiện: {valid}/{len(rows)}.'
        if unknown:text+=' Đây là tỷ lệ tối thiểu xác định được; hồ sơ thiếu dữ liệu có thể làm thay đổi tỷ lệ thực tế.'
    if p['conditions']:text+=' Điều kiện: '+(' VÀ ' if p['join']=='all' else ' HOẶC ').join(C.LABEL[c['field']]+' '+{'lt':'<','le':'≤','eq':'=','ge':'≥','gt':'>'}[c['op']]+' '+C.fmt(c['value']) for c in p['conditions'])+'.'
    if p['show_names'] and op in ('min','max','list','count','percentage'):
        text+='\n\n'+'\n'.join('- '+C.identity(s)+(f': {C.fmt(C.field(s,k))}' if k!='none' else '') for s in hits)
    if k in ('cpa','gpa_semester') or any(c['field'] in ('cpa','gpa_semester') for c in p['conditions']):text+='\n\n'+C.gpa_note()
    r=response(text,'class_roster_typed_analysis',['class_roster','typed_analytics'],[],'CLASS_STATS');r['metadata'].update(inference_source='deterministic_class_roster',advisor_experience=True,roster_plan_source=plan_source,roster_operation=op,class_roster_count=len(rows),class_scope=roster.get('class_short'))
    ctx={'kind':'class_roster_scope','scope':C.signature(roster),'topic':'typed_analysis'}
    if (p['conditions'] or op in ('min','max')) and len(q)<=700:ctx.update(analysis_plan=p,analysis_query=q)
    return r,ctx


def write_request(q,explicit,roster,prior):
    n=C.norm(q);rows=roster.get('students') or []
    # The permission boundary is independent of how the assistant phrases its answer.
    # No change is ever executed; hypothetical calculations retain their own route.
    if C.has(n,r'gia su|mo phong|what if|neu|cach|thu tuc|huong dan'):return False
    if not C.has(n,r'sua|thay doi|chinh|cap nhat|xoa|ghi de|dat lai'):return False
    if not C.has(n,r'diem|gpa|cpa|drl|tin chi|ho so|trang thai hoc vu|bang diem'):return False
    if not (explicit or E.resolve(q,rows)[0] or C.has(n,C.CLASS+'|ho so|bang diem') or (prior.get('kind')=='class_roster_scope' and C.has(n,C.REF))):return False
    return True
