"""Lexical normalization for public search. No answer bank or inferred facts."""
import re, unicodedata

def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('đ','d')) if not unicodedata.combining(c))

# Domain vocabulary, not intent-to-answer rules. Preserve punctuation/decimal values.
WORDS={'ctdt':'chương trình đào tạo','dkhp':'đăng ký học phần','cdr':'chuẩn đầu ra','cd r':'chuẩn đầu ra','tc':'tín chỉ','sv':'sinh viên','hp':'học phần','kkht':'khuyến khích học tập','nckh':'nghiên cứu khoa học','drl':'điểm rèn luyện','tn':'tốt nghiệp','xs':'xuất sắc','khmt':'khoa học máy tính','cntt':'công nghệ thông tin','httt':'hệ thống thông tin','ktmt':'kỹ thuật máy tính','ttnt':'trí tuệ nhân tạo','gdtc':'giáo dục thể chất','gdqp':'giáo dục quốc phòng','dk':'điều kiện','bn':'bao nhiêu','bnh':'bao nhiêu','ko':'không','ntn':'như thế nào'}

def normalize(q):
    q=unicodedata.normalize('NFC',q)
    # Avoid interpreting ambiguous AI as a program outside an explicit academic scope.
    q=re.sub(r'\bAI(?=\s+(?:K\d{2}|kh[oó]a\s+\d{2}|QH[- ]?20\d{2})\b)', 'Trí tuệ nhân tạo',q,flags=re.I)
    q=re.sub(r'\b(?:khóa|khoa)\s+(6[7-9]|7[01])\b',r'K\1',q,flags=re.I)
    q=re.sub(r'\b(?:năm học|nam hoc)\s+(2[0-9])\s*[/–-]\s*(2[0-9])\b',lambda m:'năm học 20'+m[1]+'-20'+m[2] if int(m[2])==int(m[1])+1 else m[0],q,flags=re.I)
    # Resolve ambiguous abbreviations only when surrounding words identify the domain.
    n=fold(q)
    finance=bool(re.search(r'\b(?:tien|dong|nop|muc thu|dinh muc|mien giam|bao nhieu tien|hoc phi|chi phi|trieu|nghin|dat hon|re hon|mot nam|1 nam|moi nam)\b',n)) or (bool(re.search(r'\b(?:tang|giam|chenh lech)\b',n)) and len(re.findall(r'\b20\d{2}\b',n))>=2 and not re.search(r'\b(?:tin chi|tc|so mon)\b',n))
    if finance and not re.search(r'\b(?:ma hp|hp tien quyet|hp bat buoc|hp tu chon|so hp|cac hp)\b',n):
        q=re.sub(r'(?i)\bhp\b','học phí',q)
    if re.search(r'\bhoc phi\b',fold(q)):
        q=re.sub(r'(?<![\d-])(?:20)?(2[0-9])\s*[/–-]\s*(2[0-9])(?![\d-])',lambda m:'20'+m[1]+'-20'+m[2] if int(m[2])==int(m[1])+1 else m[0],q)
    q=re.sub(r'(?i)\b(?:dk|đk)\b(?=\s+(?:t[oố]i|toi|t[oố]i da|hoc|học|mon|môn|hp|tc|t[ií]n))','đăng ký',q)
    # Degree rank wording, not a new policy or eligibility conclusion.
    if re.search(r'\b(?:bang|tot nghiep|ra truong)\b',fold(q)) and re.search(r'\b(?:ky luat|canh cao|hoc lai|xuat sac|gioi|hang|loai)\b',fold(q)):
        q=re.sub(r'(?i)\b(?:tụt|tut)\s+(?:hạng|hang|loại|loai|bằng|bang)\b','hạ hạng',q)
        q=re.sub(r'(?i)\b(?:bằng|bang)\s+(?:có\s+|co\s+)?(?:bị\s+|bi\s+)?(?:tụt|tut)\b','bằng bị hạ hạng',q)
        q=re.sub(r'(?i)\b(?:cảnh cáo|canh cao)\s+(?:kỷ luật|ky luat)\b','kỷ luật cảnh cáo',q)
    # Preserve course codes, personal identifiers and all numeric literals.
    return re.sub(r'(?<![\w])[^\W\d_]+(?![\w])',lambda m:WORDS.get(fold(m[0]),m[0]),q)

def public_variant(q,prior):
    from advisor_grounded_answer import PRIVATE,UNSAFE
    from advisor_source_precision import programs
    from reference_knowledge import safe_public
    from quality import norm
    n=norm(q)
    if PRIVATE.search(n) or UNSAFE.search(n) or prior.get('kind') in ('student','class_roster_scope','advisor_task','advisor_mission','semantic_task','advisor_agent') or re.search(r'\d{8,}|https?://|\S+@\S+',q):return q
    v=normalize(q)
    if v==q:return q
    # Only lexical expansion for public academic queries; never mutate private names.
    from advisor_grounded_answer import PUBLIC
    return v if safe_public(v) or PUBLIC.search(norm(v)) or programs(v) and re.search(r'\b(?:k\d{2}|qh|khoa)\b',norm(v)) else q
