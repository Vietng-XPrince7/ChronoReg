#!/usr/bin/env python3
"""Read-only QA of all public UET Markdown source families. Report locations, not personal records."""
import argparse,collections,hashlib,json,re,subprocess,sys,unicodedata
from pathlib import Path
from advisor_source_quality import repair_words,section_label
from advisor_course_reference import cells,catalog,read_source,excluded
from advisor_curriculum_overview import grouped_rows,summary
from advisor_pipe_tables import normalize_pipe_tables
from quality import norm

PREFIXES=('data/raw/uet/','data/advisor_sources/')
from regulation import TEXT
# Do not scan identified student rosters, score records or private workspaces.
PRIVATE=re.compile(r'\b(?:danh sach|bang diem|mssv|cccd|roster|student records|ho so sinh vien|diem thi ca nhan)\b')

def inventory(root):
    result=subprocess.check_output(['git','-C',str(root),'ls-files','-z','--','data/raw/uet','data/advisor_sources',TEXT],stderr=subprocess.STDOUT).decode('utf8').split('\0')
    return sorted({p for p in result if p.endswith('.md') and (p.startswith(PREFIXES) or p==TEXT) and not PRIVATE.search(norm(p.replace('_',' ').replace('-',' ')))})

def findings(text):
    issues=[];active_width=None;prev=[];seen={}
    for i,raw in enumerate(normalize_pipe_tables(text),1):
        def add(kind):issues.append({'line':i,'kind':kind})
        if repair_words(raw)!=raw:add('known_word_spacing')
        if '\ufffd' in raw or any(unicodedata.category(c)=='Co' for c in raw):add('corrupt_character')
        if re.search(r'(?i)\b(?:học\s+p\s+hần|lựa\s+chọnbổ|quy\s+địnhcủa|xét\s+tuyểnthẳng|tuyển\s+sinhth|chương\s+tr\s+ình)\b',raw):add('ocr_join_candidate')
        c=cells(raw)
        if not c:active_width=None;prev=[];continue
        if all(re.fullmatch(r'[: -]*',x) for x in c):continue
        if norm(c[0]) in ('stt','tt','so tt') and len(c)>1:active_width=len(c)
        elif active_width is not None and len(c)!=active_width:add('table_width_review')
        if re.fullmatch(r'[IVXL]+(?:\.\d+)*',c[0]):
            name=section_label(c,prev)
            if not name or not any(ch.isalpha() for ch in name):add('section_label_missing')
            elif norm(name) in ('nhom','khoi','hoc phan','cac hoc phan'):add('section_label_incomplete')
            if c[0] in seen and seen[c[0]]!=name:add('section_number_reused')
            seen[c[0]]=name
        if len(c)>=4 and c[2] and not any(v for j,v in enumerate(c) if j!=2):add('standalone_cell_fragment_review')
        prev=c
    return issues

def run(root):
    root=Path(root).resolve();results=[];stats=collections.Counter();paths=inventory(root)
    # Exact catalogue/hold verification for curriculum interpretation; all other
    # tracked sources are scanned for format defects only, never eligibility.
    cat=catalog(root);ex=cat.get('owner_excluded_documents',[])
    entries={r['content_path']:r for r in cat['records'] if r.get('content_kind') in ('curriculum','curriculum_content') and r.get('content_path') and not excluded(r,ex)}
    paths=sorted(set(paths)|{p for p in entries if p.startswith(PREFIXES) or p.startswith('tools/academic_advisor/supplement_curriculum_')})
    for rel in paths:
        row={'path':rel};issues=[]
        try:
            p=(root/rel).resolve();p.relative_to(root)
            raw=p.read_bytes();t=raw.decode('utf-8-sig');row['sha256']=hashlib.sha256(raw).hexdigest();row['lines']=len(t.splitlines())
            if PRIVATE.search(norm(rel.replace('_',' ').replace('-',' '))):continue
            issues=findings(t);row['status']='SCANNED'
            if rel in entries:
                r=entries[rel]
                try:
                    verified,_=read_source(root,rel,r['content_sha256'],r['doc_id']);rows=grouped_rows(verified,r['collection']=='official_uet_extractions');sums=summary(verified)
                    row['curriculum_rows']=len(rows);row['curriculum_summary_fields']=len(sums)
                    for g,v in rows:
                        if 'nhãn chưa rõ' in g or 'chưa xác định nhóm' in g:issues.append({'line':v['line'],'kind':'unresolved_curriculum_group'})
                    if not any(k=='total' for k,_,_ in sums):issues.append({'line':None,'kind':'curriculum_total_not_parsed'})
                except (OSError,ValueError,KeyError,TypeError,UnicodeError):row['curriculum_status']='SOURCE_UNAVAILABLE_OR_HELD'
        except (OSError,ValueError,UnicodeError):row['status']='UNREADABLE';issues.append({'line':None,'kind':'unreadable'})
        row['findings']=issues;row['finding_counts']=dict(collections.Counter(v['kind'] for v in issues));stats.update(row['finding_counts']);results.append(row)
    return {'schema':'chronoreg-source-quality-v27','status':'REVIEW_REQUIRED','qualification':'Format candidates only; no legal approval, no edits, no claim that each flag is a defect.','scanned_files':len(results),'file_status_counts':dict(collections.Counter(r['status'] for r in results)),'findings':dict(stats),'files':results}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=run(a.repo);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in r.items() if k!='files'},ensure_ascii=False))
if __name__=='__main__':main()
