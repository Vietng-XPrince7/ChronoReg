"""Resolve roster identity independently of the query operation. Read-only.
Names come exclusively from the current roster; no guessed nicknames or fuzzy auto-selection.
"""
import re, unicodedata
import advisor_class_roster as C

# Common Vietnamese chat shorthand, normalized only in intent matching, not the data.
def wording(q):
    return re.sub(r'(?i)\b(?:nnao|nnào|ntn|nào nào)\b','như nào',re.sub(r'(?i)\bhc\s+hanh\b','học hành',q))

GENERIC={'nay','ay','do','kia','nao','khac','nhat','hai','ba','nam','nu','ai','co','minh','toi','em','ban','lop','hoc','diem','tin','chi','gpa','cpa','drl','sinh','vien','hoc sinh','ca','cac','nhung','va','hoac','khong','k','gi','sao','la','so','mon','dat','no'}
ACADEMIC=r'dao nay (?:the nao|nhu nao|ra sao)|tinh hinh hoc|hoc hanh|hoc tap|hoc ra sao|hoc the nao|hoc nhu nao|hoc luc|ket qua|thanh tich|gpa|cpa|drl|diem|tin chi|\btc\b|hoc bong|kkht|canh bao|hoc vuot|ho so|bang diem|mon no|mon truot|so sanh|tien bo|sa sut|xuat sac|gioi|kha|yeu|trung binh'
PERSON_CUE=r'em|ban|sinh vien|hoc sinh|mssv|ma sinh vien'
PUBLIC=r'quy che|quy dinh|theo dieu|quyet dinh|thong tu|tuyen sinh|diem chuan|hoc phi|chuong trinh dao tao|chuan dau ra|bao luu|rut hoc phan|thu tuc|lich hoc|thoi khoa bieu|lop khac|toan truong|ngoai le|dac cach|ky luat|gia su|neu'

def aliases(rows):
    out={}
    for s in rows:
        key=C.sid(s);parts=C.norm(C.name(s)).split()
        # Contiguous suffixes are normal Vietnamese ways of addressing students.
        # Full name (including one-word aliases in source) is authoritative.
        for i in range(len(parts)):
            a=' '.join(parts[i:]);
            if a and (i==0 or (a not in GENERIC and len(a)>=2 and not a.isdecimal())):
                out.setdefault(a,set()).add(key)
    return out

def _matches(q,rows):
    q=unicodedata.normalize('NFC',wording(q));n=C.norm(q);tokens=n.split()
    if not rows:return [],[]
    ids=re.findall(r'(?<!\d)\d{8}(?!\d)',q)
    a=aliases(rows);full={C.norm(C.name(s)) for s in rows}
    explicit=list(ids);used=set();matches=[]
    # Longest match first; keep different, non-overlapping named references.
    # An alias inside a longer full name must never expand to another person.
    for term in sorted(a,key=lambda x:(-len(x.split()),-len(x),x)):
        ws=term.split();size=len(ws)
        for i in range(len(tokens)-size+1):
            if tokens[i:i+size]!=ws or used.intersection(range(i,i+size)):continue
            prev=tokens[max(0,i-3):i];after=tokens[i+size:i+size+5]
            anchored=bool(prev and (prev[-1] in ('em','ban','cua','voi','va','con','ten') or prev[-2:]==['sinh','vien'] or prev[-2:]==['hoc','sinh']))
            # A suffix at the beginning/end of an academic question also counts.
            # Avoid ambiguous ordinary vocabulary and course titles (e.g. AI).
            isfull=term in full and term not in GENERIC
            bare=n in (term,'em '+term,'ban '+term) and term not in GENERIC
            person_anchor=bool(prev and (prev[-1] in ('em','ban') or prev[-2:]==['sinh','vien'] or prev[-2:]==['hoc','sinh'] or prev[-2:]==['ten','la'] or prev[-3:]==['ten','goi','la']))
            if not isfull and not bare and not person_anchor and not (C.has(n,ACADEMIC) and (anchored or (i==0 and after and C.has(' '.join(after),ACADEMIC)))):continue
            if not C.has(n,ACADEMIC) and not person_anchor and n not in (term,'em '+term,'ban '+term):continue
            if term in GENERIC and not anchored:continue
            explicit.extend(sorted(a[term]));used.update(range(i,i+size));matches.append((i,i+size,tuple(sorted(a[term]))))
    return list(dict.fromkeys(explicit)),matches

def resolve(q,rows,prior=None):
    ids,_=_matches(q,rows);return ids,bool(ids)

def canonicalize(q,rows):
    """Replace only verified, unique name spans; preserve numeric syntax."""
    q=unicodedata.normalize('NFC',wording(q));ids,matches=_matches(q,rows)
    spans=list(re.finditer(r'[^\W_]+',q,re.UNICODE))
    if [C.norm(m[0]) for m in spans]!=C.norm(q).split():return q
    for start,end,found in sorted(matches,reverse=True):
        if len(found)==1:q=q[:spans[start].start()]+found[0]+q[spans[end-1].end():]
    return q

def unresolved_named(q):
    # Do not treat unknown explicit names as pronouns. This only flags a
    # clear person-shaped slot preceding a request; never infer an identity.
    n=C.norm(wording(q))
    m=re.search(r'\b(?:em|ban)\s+(.{1,70}?)\s+(?:hoc hanh|hoc tap|hoc ra sao|hoc the nao|hoc nhu nao|gpa|cpa|diem|co duoc hoc bong|no bao nhieu)\b',n)
    if not m:
        m=re.fullmatch(r'(?:gpa|cpa|drl|diem ren luyen) cua (.{1,70}?)(?: la bao nhieu| bao nhieu| la may| the nao)?',n)
    if not m:return False
    slot=m[1].strip()
    # An unknown identity is not inferred from an arbitrary lowercase verb phrase.
    # Require an explicitly name-like original span (capitalized words), or a name label.
    if not slot or C.has(slot,r'nay|ay|do|nao|khac|trong lop|lop|cac|nhung|bao nhieu|co|dang|can|duoc|toan truong|sinh vien|nganh|khoa|nam') or slot.isdecimal():return False
    original=re.findall(r'[^\W\d_]+',q)
    capitals=[w for w in original if w[:1].isupper() and not w.isupper() and C.norm(w) in slot.split()]
    return len(capitals)>=2 or C.has(n,r'ten la|ho ten|ten sinh vien')
