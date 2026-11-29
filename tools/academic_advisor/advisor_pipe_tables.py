"""Conservative adapter for PDF text tables with unframed pipe separators.
One input line maps to one output line. Original documents/hashes are untouched.
No guessing for absent headers, missing columns, escaped separators or mixed styles.
"""
import re
from quality import norm

_LABELS={'stt','so tt','ma hoc phan','ma so hoc phan','hoc phan','ten hoc phan','so tin chi','so tc','noi dung','thoi gian','doi tuong','muc thu','hoc phi','nganh','ghi chu','chi tieu','nam hoc','hoc ky','ngay','cong viec','don vi','so luong','diem','ma nganh','ten nganh','ma hoc phan tien quyet','ly thuyet','thuc hanh','bai tap','tu hoc'}

def normalize_pipe_tables(text):
    lines=text.splitlines();width=None
    for raw in lines:
        s=raw.strip()
        # Fully framed rows already use the existing parser. Do not infer
        # whether a leading/trailing pipe in mixed-style OCR is a blank cell.
        if not s or s.startswith('|') or s.endswith('|') or '\\|' in s or '|' not in s or s.startswith(('#','>','```','- ')):
            width=None;yield raw;continue
        c=s.split('|');n=[norm(re.sub(r'[*_]','',v)) for v in c]
        header=len(c)>=2 and sum(v in _LABELS for v in n)>=2 and all(v in _LABELS or not v for v in n)
        if header:
            width=len(c);yield '|'+s+'|';continue
        if width==len(c):
            # Keep only column positions. Subsequent readers decide whether
            # a row is evidence, a divider, a section or an invalid row.
            yield '|'+s+'|';continue
        width=None;yield raw
