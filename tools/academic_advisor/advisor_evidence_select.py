"""ID-only local evidence selector. Model cannot generate facts or alter source units.
Selection relevance/completeness is not semantic verification. No private input.
"""
import json,re,time,urllib.request
from quality import norm
from advisor_quality_gate import clean_answer
from advisor_structured_corpus import terms,phrases,meaningful,retrieval_family,requested_degree,degree_label,periods,curriculum_scope
from advisor_source_render import mapped_row,render_picked
from advisor_source_precision import programs
from local_slm import OLLAMA_TAG

def selection_model():
    # ID-only selection stays on the small pinned local model.
    return OLLAMA_TAG
from advisor_evidence_focus import narrow, finalize_focus


def candidates(q,items):
    """Only intact source units, not arbitrary substrings or unparsed table rows."""
    query=terms(q);pairs=phrases(q);family=retrieval_family(q);degree=requested_degree(q);wanted=programs(q)
    out=[]
    for p in items:
        if degree in ('thac si','tien si') and degree_label(p.title) not in (None,degree):continue
        if p.text.lstrip().startswith('|'):
            text=mapped_row(p)
            if not text:continue
            if family=='tuition' and wanted and not (wanted&programs(text)):continue
        else:
            text=clean_answer(p.text)
            if not meaningful(text) or re.search(r'[<>|]|\ufeff',text):continue
            if norm(text).strip(' .:') in {norm(x).strip(' .:') for x in p.title.split(' — ')} and not re.search(r'\d{1,2}/\d{1,2}/20\d{2}',text):continue
        # Body overlap, not just title/path, unless it is a mapped row in an explicit section.
        overlap=query&terms(text)
        if len(overlap)<min(2,len(query)) and not (p.text.startswith('|') and query&terms(p.title)):continue
        if not overlap and not p.text.startswith('|'):continue
        out.append((p,text))
    return out


def selection_payload(q,options):
    ids=[f'P{i+1}' for i in range(len(options))]
    return {'model':selection_model(),'stream':False,'think':False,'keep_alive':'10m',
      'options':{'temperature':0,'num_ctx':4096,'num_predict':96},
      'format':{'type':'object','properties':{'ids':{'type':'array','maxItems':min(4,len(ids)),'uniqueItems':True,'items':{'type':'string','enum':ids}}},'required':['ids'],'additionalProperties':False},
      'messages':[{'role':'system','content':'Chọn các mã đoạn nguồn trực tiếp trả lời câu hỏi. Không viết câu trả lời, không chép lại dữ liệu. Chọn đủ các phần được hỏi, đúng năm, khóa, bậc học, đối tượng. Chọn tối đa 4 đoạn, ưu tiên nội dung trực tiếp; không chọn tất cả chỉ vì cùng chủ đề. Không chọn tiêu đề rỗng hoặc nội dung không liên quan. Không chọn nếu nguồn không có căn cứ. Chỉ JSON {"ids":["P1"]}.'},
      {'role':'user','content':json.dumps({'question':q,'sources':[{'id':i,'title':p.title,'text':t} for i,(p,t) in zip(ids,options)]},ensure_ascii=False,separators=(',',':'))}]}


def choose(q,options,diag):
    from advisor_interactive_budget import limit_timeout
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**k):return None
    payload=selection_payload(q,options);diag.update(synthesis_model=payload['model'],num_predict=96,prompt_chars=sum(len(x['content']) for x in payload['messages']),selection_protocol='ids_only')
    req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps(payload,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
    t=time.monotonic()
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=limit_timeout(40 if payload['model']!=OLLAMA_TAG else 25)) as r:d=json.loads(r.read(262145))
        diag['done_reason']=d.get('done_reason')
        for k in ('total_duration','load_duration','prompt_eval_duration','eval_duration'):
            if isinstance(d.get(k),(int,float)):diag[k+'_ms']=round(d[k]/1e6,2)
        for k in ('eval_count','prompt_eval_count'):
            if isinstance(d.get(k),int):diag[k]=d[k]
        if d.get('done_reason')!='stop':return None
        obj=json.loads(d['message']['content']);return validate_selection(obj,options)
    except (OSError,ValueError,KeyError,TypeError):return None
    finally:diag['generation_ms']=round((time.monotonic()-t)*1000,2)


def validate_selection(obj,options):
    if not isinstance(obj,dict) or set(obj)!={'ids'} or not isinstance(obj['ids'],list) or len(obj['ids'])>8:return None
    ids=obj['ids'];out=[]
    for x in ids:
        if not isinstance(x,str) or not re.fullmatch(r'P[1-8]',x) or int(x[1:])>len(options):return None
        row=options[int(x[1:])-1]
        if row not in out:out.append(row)
    return out


def reference_request(q):
    # Personal decisions and explanations retain the pre-existing reasoning path.
    return not re.search(r'\b(?:gia su|cpa|gpa|tinh giup|em co|em bi|em da|em muon|co duoc|du dieu kien khong|tai sao|vi sao)\b',norm(q))


def select_and_render(library,q,items,diag,selector=None):
    if not reference_request(q):
        diag['outcome']='selection_requires_reasoning';return None
    raw=candidates(q,items);options=narrow(q,raw);diag['selectable_units']=len(options);diag['focus_input_units']=len(raw)
    if not options:diag['outcome']='no_intact_selectable_unit';return None
    picked=(selector or choose)(q,options,diag)
    if not picked:diag['outcome']='selector_no_supported_choice';return None
    # Do not permit model-invented text or source IDs, even through injected selectors.
    if any(row not in options for row in picked):diag['outcome']='selector_invalid_choice';return None
    picked=finalize_focus(q,options,picked)
    if not picked:diag['outcome']='selector_no_focused_choice';return None
    diag['selected_reference_units']=len(picked)
    from advisor_policy_reference import relevant
    pinned=all(relevant(q,p) for p,_ in picked)
    result=render_picked(library,q,picked,diag,'article_reference' if pinned else 'selected_reference')
    if result:
        r,ctx=result;diag['outcome']='selected_reference_partial'
        if pinned:
            r['answer']='Thông tin từ các điều khoản liên quan (chưa xác minh đủ mọi phần của câu hỏi):\n\n'+r['answer']
        r['metadata'].update(inference_source='local_evidence_selection',model_name=selection_model(),grounded_retrieval=dict(diag));return r,ctx
    return None
