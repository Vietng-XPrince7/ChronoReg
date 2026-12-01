"""Useful evidence fallback when a public-policy answer cannot be synthesized.
No inferred legal entitlement. Exact verified clauses only; never reveal a
non-policy archive, held/modified source, or irrelevant staff provision.
"""
import re
from quality import norm
from advisor_quality_gate import clean_answer
from advisor_evidence_focus import content_words
from advisor_structured_corpus import phrases

def relevant(q,p):
    from advisor_grounded_answer import SYNONYMS
    if p.article is None or p.status!='pinned_edition':return False
    n=norm(q); title=norm(p.title.split(' – ')[-1]);body=norm(p.text)
    if not re.search(r'\b(?:can bo|giang vien|coi thi|cham thi)\b',n) and re.search(r'\b(?:can bo|giang vien)\b',title):return False
    query=content_words(q); words=content_words(p.text)
    # Strong phrase evidence or at least three independently meaningful words;
    # one shared generic word cannot establish relevance.
    specific={a for a in phrases(q) if len(set(a.split())&query)>=2}
    if specific & phrases(p.text+' '+p.title):return True
    for a,b in SYNONYMS:
        if len(b.split())>=2 and re.search(r'\b'+a+r'\b',n) and re.search(r'\b'+b+r'\b',title+' '+body):return True
    return len(query&words)>=3 and len(query&words)>=.45*len(query)

def partial_reference(library,q,items,diag):
    from advisor_grounded_answer import still_valid,public_query
    from advisor_source_render import render_picked
    if not public_query(q,{}) or not items:return None
    picks=[];size=0
    for p in items:
        if not relevant(q,p):continue
        text=clean_answer(p.text)
        if not 35<=len(text)<=2100 or re.search(r'[<>|]|https?://',text):continue
        if size+len(text)>2100:continue
        picks.append((p,text));size+=len(text)
        if len(picks)>=2:break
    if not picks or not still_valid(library,[p for p,_ in picks],q):return None
    res=render_picked(library,q,picks,diag,'article_reference')
    if not res:return None
    r,ctx=res
    r['answer']='Mình chưa tổng hợp được đầy đủ câu trả lời. Dưới đây là điều khoản liên quan để bạn đối chiếu; chưa phải kết luận cho trường hợp cụ thể.\n\n'+r['answer']
    r['metadata'].update(inference_source='deterministic_policy_partial',answer_completeness='partial_reference',semantic_verified=False,quality_qualified=False)
    diag['outcome']='pinned_policy_partial';r['metadata']['grounded_retrieval']=dict(diag)
    return r,ctx
