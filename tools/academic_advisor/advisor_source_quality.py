"""Conservative OCR presentation repairs. Never modify source bytes or numeric cells.
Unknown fragments remain audit findings, not inferred facts.
"""
import re,unicodedata

# Narrow, observed Vietnamese typography variants. Do not join arbitrary syllables,
# translate proper nouns, or alter course codes, money, dates or credits.
_WORDS=(
 (r'\bS pecific P urpose\b','Specific Purpose'),
 (r'\bAircraft sStructures\b','Aircraft Structures'),
 (r'\bArtifical Intelligence\b','Artificial Intelligence'),
 (r'\bVât lý\b','Vật lý'),
 (r'\bhọc\s+p\s+hần\b','học phần'),
 (r'\bhọc\s+phầ\s+n\b','học phần'),
 (r'\bkhối\s+kiến\s+t\s+hức\b','khối kiến thức'),
 (r'\bkhối\s+kiến\s+th\s+ức\b','khối kiến thức'),
 (r'\bkhối\s+kiến\s+thứ\s+c\b','khối kiến thức'),
 (r'\bnhóm\s+các\s+h\s+ọc\s+phần\b','nhóm các học phần'),
 (r'\bnhóm\s+các\s+họ\s+c\s+phần\b','nhóm các học phần'),
 (r'\bkhóa\s+luận\s+tố\s+t\s+nghiệp\b','khóa luận tốt nghiệp'),
 (r'\bthực\s+tập\s+và\s+tố\s+t\s+nghiệp\b','thực tập và tốt nghiệp'),
 (r'\bđồ\s+án\s+tốt\s+nghi\s+ệp\b','đồ án tốt nghiệp'),
 (r'\bkhố\s+i\s+kiến\s+thức\b','khối kiến thức'),
 (r'\bnhó\s+m\s+học\s+phần\b','nhóm học phần'),
 (r'\blựa\s+chọnbổ\s+trợ\b','lựa chọn bổ trợ'),
 (r'\bchương\s+tr\s+ình\s+đào\s+tạo\b','chương trình đào tạo'),
 (r'\bkhối\s+ki\s+ến\s+thức\b','khối kiến thức'),
 (r'\b(?:học\s+phần\s+)?tiên\s+qu\s+yết\b',None),
)

def repair_words(s):
    for pattern,value in _WORDS:
        def replace(m):
            v=value if value is not None else re.sub(r'qu\s+yết','quyết',m[0],flags=re.I)
            return v[0].upper()+v[1:] if m[0][0].isupper() else v
        s=re.sub(pattern,replace,s,flags=re.I)
    return s

# Explicit column-order errors verified in the CNTT 2022–2024 table. Match
# literal cell sequences, not guessed labels or ordinal alone. The source has
# two V.2.1 rows; keep their distinct titles without renumbering either.
_GROUPS={
 ('Nhóm các','học phần về Công nghệ phần','mềm'):'Nhóm các học phần về Công nghệ phần mềm',
 ('Nhóm các','học phần về Hệ thống thông t','in'):'Nhóm các học phần về Hệ thống thông tin',
 ('Nhóm các máy tính','học phần về Mạng và truyền t','hông'):'Nhóm các học phần về Mạng và truyền thông máy tính',
 ('Nhóm các','học phần về Khoa học máy tí','nh'):'Nhóm các học phần về Khoa học máy tính',
}

# Observed multiline headings from the older HTTT, KHMT, KTMT, KTRB,
# MMT and KTVT tables. Do not apply this as a general text substitution.
_GROUPS.update({
 ('Nhóm các họ và quản lý dữ','c phần về Tích hợp dịch vụ liệu lớn'):'Nhóm các học phần về Tích hợp dịch vụ và quản lý dữ liệu lớn',
 ('Nhóm các h và phân tích','ọc phần về Khoa học dữ liệu kinh doanh'):'Nhóm các học phần về Khoa học dữ liệu và phân tích kinh doanh',
 ('Nhóm các h','ọc phần về Phát triển phần mềm v','à ứng dụn','g'):'Nhóm các học phần về Phát triển phần mềm và ứng dụng',
 ('Nhóm các h','ọc phần về Các hệ thống Ứng dụn','g Trí tuệ n','hân tạo'):'Nhóm các học phần về Các hệ thống Ứng dụng Trí tuệ nhân tạo',
 ('Nhóm các h','ọc phần về Xử lý dữ liệu thông min','h'):'Nhóm các học phần về Xử lý dữ liệu thông minh',
 ('Định hướn kế vi mạc','g chuyên sâu về Thiết h'):'Định hướng chuyên sâu về Thiết kế vi mạch',
 ('Định hướn hệ thống t','g chuyên sâu về Các ính toán thông minh'):'Định hướng chuyên sâu về Các hệ thống tính toán thông minh',
 ('Định hướn nghệ IoT','g chuyên sâu về Công'):'Định hướng chuyên sâu về Công nghệ IoT',
 ('Khối kiến t nghiệp','hức thực tập và tốt'):'Khối kiến thức thực tập và tốt nghiệp',
 ('Khối kiến nghiệp','thức thực tập và tốt'):'Khối kiến thức thực tập và tốt nghiệp',
 ('Nhóm các học','phần về Quản trị và an ninh m','ạng'):'Nhóm các học phần về Quản trị và an ninh mạng',
 ('Nhóm các học','phần về Phát triển ứng dụng In','ternet v','à Điện toá','n đám mây'):'Nhóm các học phần về Phát triển ứng dụng Internet và Điện toán đám mây',
 ('Định hướng về','Phát triển ứng dụng Internet và Đ','iện toán','đám mây'):'Định hướng về Phát triển ứng dụng Internet và Điện toán đám mây',
 ('Khối kiến t Giáo dục t phòng – an','hức chung (chưa tính hể chất, Giáo dục quốc ninh, kỹ năng bổ trợ)'):'Khối kiến thức chung (chưa tính Giáo dục thể chất, Giáo dục quốc phòng – an ninh, kỹ năng bổ trợ)',
 ('Khối kiến thức trợ, Giáo dục t – an ninh)','chung (chưa tính Kỹ năng bổ hể chất, Giáo dục quốc phòng'):'Khối kiến thức chung (chưa tính Kỹ năng bổ trợ, Giáo dục thể chất, Giáo dục quốc phòng – an ninh)',
})
_FIRST_GROUPS={
 (('Khối kiến thứ','c chung'),('( chưa tính cá Giáo dục thể – An ninh)','c học phần Kỹ năng bổ trợ, chất, Giáo dục Quốc phòng')):'Khối kiến thức chung (chưa tính các học phần Kỹ năng bổ trợ, Giáo dục thể chất, Giáo dục Quốc phòng – An ninh)',
 (('Khối kiến th','ức chung ( chưa tính các học'),('phần Kỹ năn dục Quốc p','g bổ trợ, Giáo dục thể chất, Giáo hòng – An ninh)')):'Khối kiến thức chung (chưa tính các học phần Kỹ năng bổ trợ, Giáo dục thể chất, Giáo dục Quốc phòng – An ninh)',
 (('Khối kiến','thức chung (chưa tính'),('Giáo dục t phòng – a','hể chất, Giáo dục quốc n ninh, kĩ năng bổ trợ)')):'Khối kiến thức chung (chưa tính Giáo dục thể chất, Giáo dục quốc phòng – an ninh, kĩ năng bổ trợ)',
 (('Khối kiến thức chung',),('( Chưa tính các học phần Giá ninh)','o dục thể chất, Giáo dục quốc phòng-an')):'Khối kiến thức chung (Chưa tính các học phần Giáo dục thể chất, Giáo dục quốc phòng-an ninh)',
 (('Khối kiến thức chung',),('( chưa tính Giáo dục thể chất, Giáo dục quốc phòng – an ninh)',)):'Khối kiến thức chung (chưa tính Giáo dục thể chất, Giáo dục quốc phòng – an ninh)',
}
# cells() inserts spaces for Markdown markers; normalize punctuation spacing
# for lookup only. The output strings above retain the actual source content.
def _key(parts):
    return tuple(re.sub(r'\s+\)', ')', re.sub(r'\(\s+', '(', ' '.join(x.split()))) for x in parts)
_GROUPS={_key(k):v for k,v in _GROUPS.items()}
_FIRST_GROUPS={(_key(a),_key(b)):v for (a,b),v in _FIRST_GROUPS.items()}

SECTION_ID=re.compile(r'[IVXL]+(?:\.\d+[A-Z]?)*')
def section_id(value):return bool(SECTION_ID.fullmatch(value))
def section_depth(value):return len(value.split('.'))+int(bool(re.search(r'\d[A-Z]$',value)))

# Only the observed legacy Symbol-font date separator; never replace other
# private-use characters or guess missing dates/formulas.
_DATE_PAIR=re.compile(r'(\d{1,2}/\d{1,2}/20\d{2})\s*\uf0b8\s*(\d{1,2}/\d{1,2}/20\d{2})')
def date_separator(s):return _DATE_PAIR.sub(r'\1 – \2',s)

def section_label(c,previous=()):
    if not c or not section_id(c[0]):return ''
    parts=[]
    for v in c[1:]:
        if not v:continue
        if re.fullmatch(r'\d[\d\s.,/]*',v):break
        parts.append(v)
    if _key(parts) in _GROUPS:return _GROUPS[_key(parts)]
    prior=tuple(v for v in previous[1:] if v) if previous and not previous[0] else ()
    if c[0]=='I' and (_key(prior),_key(parts)) in _FIRST_GROUPS:return _FIRST_GROUPS[(_key(prior),_key(parts))]
    if c[0]=='I' and tuple(parts)==('dục thể ch an ninh, kĩ','ất, Giáo dục quốc phòng – năng bổ trợ)') and tuple(v for v in previous if v)==('Khối kiến','thức chung (chưa tính Giáo'):
        return 'Khối kiến thức chung (chưa tính Giáo dục thể chất, Giáo dục quốc phòng – an ninh, kĩ năng bổ trợ)'
    # Other source headings may have text in several cells. Preserve text order;
    # do not guess meanings from group numbers. Stop at a literal numeric cell.
    return repair_words(' '.join(parts))

def vietnamese_fragment(s):
    return any(unicodedata.category(v)=='Mn' for v in unicodedata.normalize('NFD',s)) or bool(re.search('[đĐ]',s))

# A bilingual fragment belongs to a specific earlier course in the inspected
# OCR edition. Only attach if both the literal fragment and course/name match,
# and it is the only occurrence within the bounded source window. Keep lines.
_TRAILING=(
 ('PEC1008','Kinh tế chính trị Mác – Lênin Marx-Lenin Political','Economy'),
 ('PHI1002','Chủ nghĩa xã hội khoa học','Scientific Socialism'),
 ('THL1057','Nhà nước và pháp luật đại cương','General State and Law'),
 ('INT2204','Lập trình hướng đối tượng','Object-oriented Programming'),
 ('INT3301','Thực hành hệ điều hành mạng','Network Operating System Lab'),
)

def restore_trailing(rows,lines,cells):
    for code,name,fragment in _TRAILING:
        for row in rows:
            if row['code']!=code or row['name_excerpt']!=name:continue
            start=row['line']; hits=[]
            for i in range(start,min(len(lines),start+12)):
                c=cells(lines[i])
                if len(c)>=4 and c[2]==fragment and not any(v for j,v in enumerate(c) if j!=2):hits.append(i+1)
            if len(hits)!=1:continue
            # No intervening actual course row; avoid assigning a later fragment
            # back to an unrelated course even if its name appears elsewhere.
            pos=hits[0]
            if any(start<r['line']<pos for r in rows):continue
            row['name_excerpt']+=' '+fragment
            row['name_source_lines']=sorted(set(row.get('name_source_lines',[start])+[pos]))
            for other in rows:
                if other is row:continue
                if pos in other.get('name_source_lines',[]) and other['name_excerpt'].startswith(fragment+' '):
                    other['name_excerpt']=other['name_excerpt'][len(fragment)+1:]
                    other['name_source_lines']=[i for i in other['name_source_lines'] if i!=pos]
    return rows
