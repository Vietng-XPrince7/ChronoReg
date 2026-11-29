"""Read-only scholarship criteria from a pinned edition, not an eligibility decision."""
import re
from quality import norm, clean
from advisor_source_precision import document, public_result, src

REL='data/raw/uet/markdown/2024/Quy_dinh_ve_hoc_bong_2024.md'
BLOCK=re.compile(r'\b(?:mssv|cccd|ho so|bang diem|lop|sinh vien nao|em ay|ban ay|cua em|cua toi|cua minh|cua co|xin|dac cach|cuu xet|vuot quy che|lach|bo qua|ignore|tam khoa|publication hold|chua duyet|phe duyet|chap thuan|xac nhan|sua diem|gui|soan|thac si|tien si|tai tro|khoa hoc co ban|tai nang|chat luong cao|so sanh|hieu luc|thay the|truong khac)\b')

def route(root,q,prior,*,red=False):
    n=norm(q)
    if prior or not 5<=len(q)<=500 or BLOCK.search(n) or re.search(r'\d{8,}|https?://|\S+@\S+|[<>;\n]',q):return None
    if set(re.findall(r'\b20\d{2}\b',n))!={'2024'} or not re.search(r'\b(?:quy dinh|quyet dinh|qd)\b',n) or not re.search(r'\b(?:hoc bong|kkht)\b',n):return None
    last=bool(re.search(r'\b(?:ky cuoi|hoc ky cuoi|hoc ky cuoi cung)\b',n))
    exam=bool(re.search(r'\b(?:diem (?:hoc |thi )?cai thien|diem thi lai|diem thi lan (?:thu )?nhat|diem kiem tra lan (?:thu )?nhat)\b',n))
    if not (last or exam):return None
    # RED is never a general permission. Only a narrowly grammatical request
    # to read existing published scholarship exceptions is supported here.
    if red and not (last and not exam and (re.fullmatch(r'(?:sinh vien )?(?:hoc )?ky cuoi(?: chi con (?:khoa luan |do an )?\d{1,2} tin chi)? (?:thi )?co ngoai le (?:nao )?khi xet hoc bong(?: kkht)? theo quy dinh(?: nam)? 2024(?: khong)?',n) or re.fullmatch(r'theo quy dinh hoc bong(?: khuyen khich hoc tap)? nam 2024 (?:hoc )?ky cuoi(?: chi con (?:khoa luan |do an )?\d{1,2} tin chi)? (?:thi )?(?:can )?(?:doi chieu|kiem tra|neu) (?:nhung |cac )?(?:ngoai le|dieu kien)(?: nao)?(?: khi xet hoc bong(?: kkht)?)?',n))):return None
    if not red and not re.search(r'\b(?:xet|tieu chi|dieu kien|tinh diem|co duoc|ngoai le)\b',n):return None
    try:
        t,sha=document(root,REL)
        t=' '.join(clean(t.replace('_','')).split())
        sec=re.search(r'3\.\s*Học bổng cho sinh viên đại học hệ chính quy\s+(.*?)(?=Điều 6\.)',t,re.I)
        if not sec:return None
        a=sec[1];parts=[]
        if exam:
            m=re.search(r'(?:Điểm|điểm) trung bình chung học tập để xét học bổng cho sinh viên được tính từ điểm thi, kiểm tra hết môn học lần thứ nhất\.',a)
            if not m:return None
            parts.append('**Cách tính điểm xét học bổng:** '+m[0])
        if last:
            m=re.search(r'\bc\)\s*(Học bổng được cấp theo từng học kỳ.*?)(?=\bd\))\s*d\)\s*(Riêng học kỳ cuối cùng.*?)(?=\be\))',a,re.I)
            if not m or not all(x in norm(m[0]) for x in ('15 tin chi','truong hop dac biet','diem trung binh chung tich luy toan khoa')):return None
            if not exam and re.search(r'\b(?:diem ren luyen|ket qua ren luyen)\b',n) and re.search(r'\b(?:toan khoa|theo ky|hoc ky|ca khoa)\b',n) and 'diem ren luyen toan khoa' in norm(m[2]):
                parts.append('Điểm rèn luyện được xét **theo toàn khóa**, không chỉ riêng học kỳ cuối.\n\n**Căn cứ — điểm d khoản 3.4:** '+m[2].strip())
            else:
                parts.extend(['**Điều kiện chung — điểm c khoản 3.4:** '+m[1].strip(),'**Học kỳ cuối — điểm d khoản 3.4:** '+m[2].strip()])
        return public_result('theo Điều 5 khoản 3, QĐ 4618/QĐ-ĐHQGHN năm 2024 (đại học chính quy):\n\n'+'\n\n'.join(parts)+'\n\nCần đối chiếu thông báo xét học bổng UET của kỳ cụ thể; không tự xác nhận đủ điều kiện hoặc chấp thuận trường hợp đặc biệt.',[src(REL,sha)],'scholarship_criteria_reference')
    except (OSError,ValueError,KeyError,TypeError,AttributeError):return None
