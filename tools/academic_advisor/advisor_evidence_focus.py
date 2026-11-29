"""Query-dependent evidence focusing. No answer templates or new facts.
Keep provenance and original complete units; lexical relevance is not entailment.
"""
import math,re
from collections import Counter
from quality import norm
from advisor_structured_corpus import terms,phrases,query_words,periods,curriculum_scope

# Broad retrieval words are weak evidence of an answer by themselves.
GENERIC=set('quy dinh quy che thong tin dieu kien doi tuong muc cac theo nam hoc sinh vien truong dai hoc dao tao chuong trinh can cu so sanh khac nhau ket qua bao gom neu noi the nao nao gi dieu khoan'.split())

def content_words(t):
    return {w for w in terms(t) if w not in GENERIC and not w.isdigit()}

def focus_scores(q,options):
    """Independent body match, specific phrase match, low-weight header match.
    Terms present in many candidates get less weight; heading alone cannot win.
    """
    base=content_words(q); _,extra=query_words(q); extra-=GENERIC
    query_pairs={p for p in phrases(q) if set(p.split()) & base}
    body=[content_words(t) for _,t in options]
    df=Counter(w for b in body for w in b);n=len(options)
    def idf(w):return 1+math.log((n+1)/(df[w]+1))
    out=[]
    for (p,t),b in zip(options,body):
        direct=base&b; expanded=extra&b
        if not direct and not expanded:out.append(0.0);continue
        matches=query_pairs&phrases(t)
        if len(base)>=3 and len(direct|expanded)<2 and not matches:out.append(0.0);continue
        # Prefer the body, not just ubiquitous document titles.
        value=sum(idf(w) for w in direct)+.35*sum(idf(w) for w in expanded-direct)
        value+=1.6*sum(max((idf(w) for w in pair.split() if w in base),default=1) for pair in matches)
        value+=.25*sum(idf(w) for w in base&content_words(p.title))
        value/=1+max(0,len(t)-500)/2500
        # Introductory headings and OCR fragments must not be promoted as answers.
        if re.search(r'\b(?:tran trong thong bao|pham vi dieu chinh)\b',norm(t)) and len(t)<280:value*=.45
        out.append(value)
    return out

def edition_key(p):
    if p.chunk and p.chunk.years:return min(p.chunk.years)
    return 2022 if p.article is not None else None

def narrow(q,options,limit=6):
    """Bound candidate set before model call; reserve each requested edition.
    Unrelated material is not appended merely to meet a quota.
    """
    if not options:return []
    scores=focus_scores(q,options);order=sorted(range(len(options)),key=lambda i:(-scores[i],i))
    _,cohorts,sq=curriculum_scope(q);years,_=periods(sq);wanted=cohorts or years
    groups=sorted(wanted) if len(wanted)>1 else [None]
    keep=[]
    for y in groups:
        eligible=[i for i in order if (y is None or edition_key(options[i][0])==y) and scores[i]>0]
        if not eligible:continue
        peak=scores[eligible[0]];cap=max(1,limit//len(groups)) if y is not None else limit
        for i in eligible:
            if scores[i]<peak*.52 or len([j for j in keep if j in eligible])>=cap:break
            keep.append(i)
    # Single weakly matching candidate is still a reference, not a certified answer.
    return [options[i] for i in keep[:limit]]

def finalize_focus(q,options,picked,limit=4):
    """Guard against the model selecting every provided unit. Preserve explicit
    edition balance; avoid automatic inclusion of unrelated unselected sources.
    """
    if not picked:return []
    selected=[r for r in options if r in picked]
    if not selected:return []
    scores=focus_scores(q,options);lookup={id(r):s for r,s in zip(options,scores)}
    _,cohorts,sq=curriculum_scope(q);years,_=periods(sq);wanted=cohorts or years
    groups=sorted(wanted) if len(wanted)>1 else [None]
    out=[]
    for y in groups:
        group=[r for r in selected if y is None or edition_key(r[0])==y]
        if not group:continue
        group.sort(key=lambda r:-lookup[id(r)])
        peak=lookup[id(group[0])];cap=max(1,limit//len(groups)) if y is not None else limit
        for r in group[:cap]:
            if lookup[id(r)]>=peak*.58 and lookup[id(r)]>0:out.append(r)
    return out
