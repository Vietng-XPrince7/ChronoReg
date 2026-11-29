"""Local, read-only source inventory and retrieval probes; NOT a QA benchmark."""
import argparse,json,time,statistics,math
from collections import Counter
from pathlib import Path
from advisor_structured_corpus import get,terms
from reference_knowledge import ReferenceLibrary

def audit(root,probe=False):
    lib=ReferenceLibrary(root);corpus=get(lib);report=corpus.inventory()
    if probe:
        # Document-derived probes measure reachability, not independent QA accuracy.
        best={};df={w:len(post) for w,post in corpus.postings.items()}
        for i,c in enumerate(corpus.rows):
            if corpus.types[i] not in ('prose','long_prose','table_row','table_group'):continue
            words=terms(c.text)&terms(c.heading)
            if len(words)<2:words=terms(c.text)
            words=sorted(words,key=lambda w:(df.get(w,0),w))[:7]
            if len(words)<2:continue
            score=sum(1/max(1,df.get(w,1)) for w in words)
            if c.path not in best or score>best[c.path][0]:best[c.path]=(score,i,words)
        probes=[]
        for path,(_,i,words) in sorted(best.items()):
            c=corpus.rows[i];q=' '.join(words)
            if c.years and c.cohort_from is None:q+=' năm '+str(min(c.years))
            try:
                with lib.lock:rows,stats=corpus.search(lib,q)
                probes.append({'path':path,'found_in_top_results':any(r.path==path for r in rows),'candidate_count':stats['candidate_count'],'retrieval_ms':stats['retrieval_ms']})
            except (OSError,ValueError,KeyError,TypeError) as exc:probes.append({'path':path,'found_in_top_results':False,'error':type(exc).__name__})
        timings=sorted(x['retrieval_ms'] for x in probes if 'retrieval_ms' in x)
        report['retrieval_latency_ms']={'count':len(timings),'mean':round(statistics.mean(timings),2),'median':round(statistics.median(timings),2),'p95':timings[math.ceil(.95*len(timings))-1],'max':max(timings)} if timings else {}
        report['document_derived_probes']={'attempted':len(probes),'found':sum(x['found_in_top_results'] for x in probes),'cases':probes,'qualification':'DOCUMENT_DERIVED_REACHABILITY_NOT_BLIND_QA'}
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--self-probe',action='store_true');a=p.parse_args()
    r=audit(a.repo.resolve(),a.self_probe);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in r.items() if k not in ('files','non_markdown_inventory','additional_curated_inventory','document_derived_probes')},ensure_ascii=False));print('STRUCTURED_CORPUS_AUDIT_COMPLETE',a.out)
