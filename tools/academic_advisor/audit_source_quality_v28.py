#!/usr/bin/env python3
"""Read-only source QA with separate parsed and raw signals; no source text export."""
import argparse,collections,datetime,hashlib,json,re
from pathlib import Path
from audit_source_quality_v27 import run as raw_audit
from advisor_source_quality import date_separator

DATE_RANGE=re.compile(r'(?<!\d)(\d{1,2}/\d{1,2}/20\d{2})\s*(?:\uf0b8|÷|–|—|-)\s*(\d{1,2}/\d{1,2}/20\d{2})(?!\d)')

def triage(text):
    result=[]
    for i,line in enumerate(text.splitlines(),1):
        if date_separator(line)!=line:
            result.append({'line':i,'kind':'legacy_date_separator'})
        for m in DATE_RANGE.finditer(line):
            try:a,b=(datetime.datetime.strptime(v,'%d/%m/%Y').date() for v in m.groups())
            except ValueError:
                result.append({'line':i,'kind':'invalid_calendar_date'});continue
            if a>b:result.append({'line':i,'kind':'reversed_date_range'})
    return result

def run(root):
    root=Path(root).resolve();r=raw_audit(root);r['schema']='chronoreg-source-quality-v28';r['qualification']='Raw format signals are not confirmed defects. Parsed group flags reflect current reader. Dates and source bytes are never changed.'
    raw=collections.Counter();parsed=collections.Counter();extra=collections.Counter();changed=[]
    for f in r['files']:
        for kind,count in f['finding_counts'].items():
            (parsed if kind in ('unresolved_curriculum_group','curriculum_total_not_parsed') else raw)[kind]+=count
        if f['status']!='SCANNED':continue
        try:
            p=(root/f['path']).resolve();p.relative_to(root);b=p.read_bytes()
            if hashlib.sha256(b).hexdigest()!=f['sha256']:changed.append(f['path']);continue
            # No source text is written to the report. Calendar-specific checks
            # avoid interpreting unrelated policy dates as schedule intervals.
            if not re.search(r'ke_hoach_hoc_tap|/calendar(?:_2022)?/',f['path'],re.I):continue
            t=triage(b.decode('utf-8-sig'));f['calendar_review']=t;extra.update(v['kind'] for v in t)
        except (OSError,ValueError,UnicodeError):changed.append(f['path'])
    r['raw_format_signals']=dict(raw);r['parsed_curriculum_signals']=dict(parsed);r['calendar_review_counts']=dict(extra);r['changed_during_scan']=changed
    return r

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=run(a.repo);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in r.items() if k!='files'},ensure_ascii=False))
if __name__=='__main__':main()
