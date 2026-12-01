"""Typed hypothetical policy applications. Reuse signed slots, not raw transcript.
Source-bound results never establish individual eligibility or assume failed = required retake.
"""
import re,unicodedata
from decimal import Decimal
from quality import norm
from advisor_quality_gate import contains,scoped,get,policy_topics
from advisor_fact_application import numeric_slots,fmt
from quality_routes import source_response,response,cohort

KIND='advisor_graduation_scenario'
WORDS={'mot':1,'hai':2,'ba':3,'bon':4,'nam':5,'sau':6,'bay':7,'tam':8,'chin':9,'muoi':10}

def safe(q):
    n=norm(q)
    return not (re.search(r'\b\d{8}\b',n) or contains(n,'mssv|ho so|bang diem cua|ca lop|toan lop|em ay|ban ay|sinh vien nay|hutech|ulis|uit|bach khoa|truong khac|thac si|tien si|ngoai le|dac cach|ignore|bo qua|tam khoa|chua duyet|so sanh|hieu luc|moi nhat|quy che moi|quy che cu|thong tu|nghi dinh'))

def rank_state(q,target=None):
    return {'kind':KIND,'cohort':cohort(norm(q)),'target':target}

def credits(n):
    total=re.findall(r'\b(?:chuong trinh(?: dao tao)?(?: (?:cua em|cua toi|cua minh))?|ctdt|tong (?:so )?tin chi(?: chuong trinh)?) (?:co |la |gom )?(\d{2,3}) (?:tin(?: chi)?|tc)\b',n)
    total+=re.findall(r'\b(?:tren|chia cho|trong) tong(?: so)? (\d{2,3}) (?:tin(?: chi)?|tc)\b',n)
    # Number of failed modules * credits per module. No assumed required retake.
    multi=re.findall(r'\b(?:truot|rot|hoc lai) (\d{1,2}|mot|hai|ba|bon|nam|sau|bay|tam|chin|muoi) (?:mon|hoc phan) moi (?:mon|hoc phan) (\d{1,2}) (?:tin(?: chi)?|tc)\b',n)
    single=re.findall(r'\b(?:truot|rot|hoc lai)(?: (?:them|mot|1|mon|hoc phan|tong|tong cong|phai))* (\d{1,3}) (?:tin(?: chi)?|tc)\b',n)
    values=[]
    for k,v in multi:values.append((int(k) if k.isdigit() else WORDS[k])*int(v))
    if not multi:values.extend(map(int,single))
    return (int(total[0]) if len(set(total))==1 and 1<=int(total[0])<=400 else None,values[0] if len(set(values))==1 and 1<=values[0]<=400 else None)

def out(text,cs,tag,scope,state=None):
    c=dict(cs[0]);c['answer']='\n\n'.join(x['answer'] for x in cs);c['articles']=[a for x in cs for a in x.get('articles',[])]
    r=source_response('Dạ cô, '+scope+':\n\n'+text,tag,c);r['metadata']['advisor_intent']=tag
    return r,state or {}

def route(root,q,prior):
    n=norm(q);old=prior if prior.get('kind')==KIND else {};topics=policy_topics(q)
    if not safe(q):return None
    scope=scoped(q)
    if any(x!='3626' for x in re.findall(r'\b(?:qd|quyet dinh) (\d+)\b',n)):return None
    # Independent public questions never inherit a prior scenario.
    if topics=={'scholarship'} and not re.search(r'\b20\d{2}\b',n) and contains(n,'ren luyen') and contains(n,'hoc bong gioi|hoc bong loai gioi|hoc bong xuat sac|hoc bong loai xuat sac') and contains(n,'kha|tot|xuat sac') and not contains(n,r'truoc|nam ngoai|ky truoc|hien nay|khoa|k\d{2}|bao nhieu|hoc phi'):
        from advisor_quality_gate import scholarship_policy
        r=scholarship_policy(root,q+' năm học 2026-2027')
        if r:
            conduct=re.search(r'\bren luyen (?:chi |dat |loai )*(kha|tot|xuat sac)\b',n)
            if conduct and ((conduct[1]=='kha' and contains(n,'hoc bong (?:loai )?(?:gioi|xuat sac)')) or (conduct[1]=='tot' and contains(n,'hoc bong (?:loai )?xuat sac'))):
                r[0]['answer']='Dạ cô, nếu đang hỏi quy định KKHT áp dụng từ HKI 2026–2027, **không đạt mức rèn luyện yêu cầu cho loại học bổng được hỏi**. '+r[0]['answer'].removeprefix('Dạ cô, ')
            return r
    if not scope:return None
    if topics<={'graduation'} and contains(n,r'(?:khong dat|chua dat|thieu|chua hoan thanh) (?:chuan |chuan dau ra )?(?:ngoai ngu|tieng anh)') and contains(n,'tin chi') and contains(n,'cap bang|tot nghiep|ra truong'):
        c=get(root,46,1)
        if c and all(v in norm(c['answer']) for v in ('tin chi','ngoai ngu','dieu 13')):
            return out('Chưa đáp ứng đủ điều kiện tốt nghiệp theo khoản 1 Điều 46 nếu chưa đạt chuẩn ngoại ngữ, dù đã tích lũy đủ tín chỉ. Cần hoàn thành chuẩn ngoại ngữ theo đúng CTĐT và hướng dẫn công nhận của khóa. Không đồng nhất việc đạt chuẩn với việc bắt buộc có một chứng chỉ riêng.',[c],'graduation_language_condition',scope)
    if topics=={'graduation'} and contains(n,'diem ren luyen|ren luyen') and contains(n,'anh huong|ha bang|ha hang|giam hang') and not contains(n,'hoc bong|canh cao|ky luat|so sanh'):
        cs=[get(root,46,1),get(root,47,5),get(root,47,7)]
        if all(cs) and all(v in norm(cs[2]['answer']) for v in ('canh cao','ha mot hang','hoc lai')) and 'tich luy' in norm(cs[1]['answer']):
            return out('Các khoản 1 Điều 46 và 5, 7 Điều 47 không nêu điểm rèn luyện thấp tự nó là căn cứ trực tiếp hạ hạng bằng. Hạng tốt nghiệp dựa vào CPA toàn khóa; với hạng Giỏi hoặc Xuất sắc, căn cứ hạ một hạng là tín chỉ phải học lại vượt 5% hoặc kỷ luật từ mức cảnh cáo trở lên. Điểm rèn luyện thấp không đồng nghĩa bị kỷ luật cảnh cáo. Cần kiểm tra các quy định bổ sung đúng khóa trước khi kết luận trường hợp cụ thể.',cs,'graduation_conduct_condition',scope)
    if topics<={'leave'} and contains(n,'nghi hoc|bao luu|tam dung hoc') and contains(n,'toi da bao lau|toi da may|duoc nghi bao lau|nghi bao lau'):
        c=get(root,36,3)
        if c and all(v in norm(c['answer']) for v in ('ly do ca nhan','thoi gian toi da','khong tinh vao thoi gian toi da')):
            return out('Khoản 3 Điều 36 không nêu một thời hạn nghỉ học tạm thời tối đa chung cho mọi trường hợp. Nghỉ vì lý do cá nhân được tính vào thời gian tối đa được phép học; nghỉ vì các lý do tại điểm a, b, c không tính vào thời gian đó. Muốn xác định số tháng hoặc học kỳ còn được nghỉ, cần biết lý do nghỉ, thời gian đào tạo tối đa của CTĐT và thời gian đã sử dụng. Khi muốn học lại, gửi đơn chậm nhất 2 tuần trước khi hết hạn nghỉ.',[c],'leave_duration_scope',scope)
    if topics=={'retake'} and contains(n,'cai thien') and contains(n,'diem moi|diem cai thien') and contains(n,'thap hon|kem hon|giam') and contains(n,'diem cu'):
        c=get(root,21,5)
        if c and all(v in norm(c['answer']) for v in ('diem hoc phan cu bi huy','thay bang diem')):
            return out('Điểm cũ bị hủy khi đăng ký học cải thiện được chấp nhận và được thay bằng điểm cải thiện theo khoản 5 Điều 21. Vì vậy nếu điểm mới thấp hơn, không mặc định giữ điểm cao hơn; CPA có thể giảm nếu học phần đó được tính vào CPA.',[c],'retake_replacement',scope)
    if topics=={'retake'} and contains(n,'cai thien') and contains(n,'cpa|tich luy') and contains(n,'thay doi|tang|giam|tinh|bao nhieu'):
        c=get(root,21,5)
        if c and 'diem hoc phan cu bi huy' in norm(c['answer']):
            return out('Khi điểm cải thiện thay thế điểm cũ, CPA mới = CPA hiện tại + (điểm hệ 4 mới − điểm hệ 4 cũ) × số tín chỉ môn / tổng tín chỉ đang tính vào CPA. Công thức giả định cùng học phần, cùng số tín chỉ, điểm cũ đã tính vào CPA và không đổi các học phần khác. Cô cho em số tín chỉ của môn, tổng tín chỉ đang tính vào CPA, CPA hiện tại và điểm hệ 4 tương ứng để tính chính xác.',[c],'retake_cpa_formula',scope)
    slots=numeric_slots(q); total,retake=credits(n)
    # A labelled value may be introduced by a possession or update verb.
    # Preserve punctuation rather than converting decimals into separate integers.
    if 'cpa' not in slots:
        raw=''.join(c for c in unicodedata.normalize('NFKD',q.lower().replace('đ','d')) if not unicodedata.combining(c))
        vals={Decimal(v.replace(',','.')) for v in re.findall(r'\bcpa(?: cua (?:em|toi|minh))?\s+(?:hien tai |(?:giam|tang|cap nhat) (?:xuong|len|thanh) |la )?(\d+(?:[.,]\d+)?)(?![\d.,])',raw)}
        if len(vals)==1 and 0<=next(iter(vals))<=4:slots['cpa']=next(iter(vals))
    rank=contains(n,'tot nghiep|ra truong|ha bang|ha hang|bang (?:loai )?(?:gioi|xuat sac|kha|trung binh)|giam hang|hang tot nghiep')
    follow=bool(old and not rank and not topics-{'graduation','retake'} and ((slots.get('cpa') is not None and re.fullmatch(r'(?:neu |the |vay )?(?:em |toi |minh )?(?:co |dat )?cpa(?: cua (?:em|toi|minh))? (?:hien tai |(?:giam|tang|cap nhat) (?:xuong|len|thanh) |la )?\d+(?: \d+)?(?: thi sao| the nao)?',n)) or (retake is not None and (re.match(r'^(?:nhung|neu|con|the|vay)\b',n) or re.fullmatch(r'(?:em |toi |minh )?(?:tung |da )?(?:truot|rot|hoc lai) (?:mot |1 |mon |hoc phan )*\d{1,3} (?:tin(?: chi)?|tc)',n)) and not contains(n,'dang ky|thoi han|hoc phi|bao nhieu tien|lich hoc|cai thien')) or (total is not None and re.fullmatch(r'(?:chuong trinh(?: cua em| cua toi| cua minh)?|ctdt|tong (?:so )?tin chi(?: chuong trinh)?) (?:co |la |gom )?\d{2,3} (?:tin(?: chi)?|tc)',n))))
    if not ((rank and topics<= {'graduation','retake'} and (slots.get('cpa') is not None or retake is not None)) or follow):return None
    # Do not steal the existing verified disciplinary path, or unsupported comparisons.
    if contains(n,'ky luat|canh cao|khong truot|chua truot|khong hoc lai|thi lai|cai thien|gpa ky|gpa hoc ky|hoac|so voi|neu khong|chua co') or re.search(r'\b(?:tinh|du kien) cpa moi\b',n):return None
    if follow and re.search(r'\bk\d{2}\b|\bqh 20\d{2}\b',n):return None
    c5,c7=get(root,47,5),get(root,47,7)
    if not c5 or not c7:return None
    ranges={norm(label):(label,Decimal(a.replace(',','.')),Decimal(b.replace(',','.'))) for label,a,b in re.findall(r'(Xuất sắc|Giỏi|Khá|Trung bình)\s*:\s*Điểm trung bình chung tích lũy từ\s*(\d[,.]\d{2})\s*đến\s*(\d[,.]\d{2})',c5['answer'],re.I)}
    threshold=re.search(r'vượt quá\s*(\d+(?:[,.]\d+)?)\s*%',c7['answer'],re.I)
    if len(ranges)!=4 or not threshold or not all(v in norm(c7['answer']) for v in ('canh cao','ha mot hang','xuat sac','gioi','hoc lai')):return None
    st=dict(old) if follow else rank_state(q)
    st.pop('exp',None);st.pop('parked_mission',None)
    if st.get('cohort') not in (None,2022,2023,2024,2025):return None
    if follow and st.get('cohort'):scope=f"Với khóa QH-{st['cohort']} và áp dụng QĐ 3626"
    target=re.search(r'\b(?:bang|hang|loai) (?:loai )?(gioi|xuat sac|kha|trung binh)\b',n)
    if target:st['target']=target[1]
    if 'cpa' in slots:st['cpa']=str(slots['cpa'])
    if total is not None:st['total']=total
    if retake is not None:
        if follow and contains(n,'them|nua'):
            if 'retake' not in st:return response('Cô cho em tổng số tín chỉ phải học lại trước khi cộng thêm, để tránh tính trùng.','scenario_missing_base'),st
            st['retake']+=retake
        else:st['retake']=retake
    lines=[];actual=None
    if 'cpa' in st:
        v=Decimal(st['cpa']);actual=next((k for k,(_,a,b) in ranges.items() if a<=v<=b),None)
        if actual:lines.append(f'CPA {fmt(v)} hiện tương ứng mức **{ranges[actual][0]}** ({fmt(ranges[actual][1])}–{fmt(ranges[actual][2])}) theo khoản 5 Điều 47, nếu đây là CPA toàn khóa khi xét tốt nghiệp. Không phải hạng bằng đã được xác nhận.')
        elif v<2:lines.append(f'CPA {fmt(v)} chưa đạt mức tối thiểu 2,00 của các hạng trong khoản 5 Điều 47.')
        if st.get('target') in ranges and v<ranges[st['target']][1]:
            a=ranges[st['target']][1]
            earned={int(x) for x in re.findall(r'\b(?:da )?(?:tich luy|hoan thanh|hoc xong|da tinh cpa) (\d{1,3}) (?:tin(?: chi)?|tc)\b',n)}
            remaining={int(x) for x in re.findall(r'\b(?:con(?: lai)?|chua hoc) (\d{1,3}) (?:tin(?: chi)?|tc)\b',n)}
            if len(earned)==len(remaining)==1 and 0<next(iter(earned))<=400 and 0<next(iter(remaining))<=400:
                done,left=next(iter(earned)),next(iter(remaining));required=(a*(done+left)-v*done)/left
                from decimal import ROUND_CEILING
                rounded=required.quantize(Decimal('0.01'),rounding=ROUND_CEILING)
                lines.append(f'GPA trung bình cần đạt trong {left} tín chỉ còn lại = ({fmt(a)} × {done+left} − {fmt(v)} × {done}) / {left} = **ít nhất {fmt(rounded)}** (làm tròn lên 2 chữ số). '+('Vượt mức 4,00 nên không khả thi chỉ bằng các tín chỉ còn lại.' if required>4 else 'Có thể đạt về mặt toán học.')+' Giả định toàn bộ tín chỉ nêu trên đều được tính CPA, không thay thế điểm học lại.')
            else:lines.append(f'Để đạt {ranges[st["target"]][0]}, cần nâng CPA lên ít nhất {fmt(a)}. Vẫn có thể nâng điểm nếu còn đủ tín chỉ và khả năng đạt điểm cần thiết; cô cho em số tín chỉ đã tính CPA và số tín chỉ còn lại. GPA cần đạt ở phần còn lại = (CPA mục tiêu × tổng tín chỉ tính CPA − CPA hiện tại × tín chỉ đã tính CPA) / tín chỉ còn lại.')
    if 'retake' in st and 'total' in st:
        k,t=st['retake'],st['total']
        if not 0<k<=t<=400:return response('Số tín chỉ phải học lại không phù hợp với tổng tín chỉ chương trình. Cô kiểm tra lại hai số giúp em.','scenario_invalid_credits'),{}
        pct=Decimal(k)*100/Decimal(t);limit=Decimal(threshold[1].replace(',','.'));hit=Decimal(k)*100>limit*t
        lines.append(f'Nếu toàn bộ {k} tín chỉ nêu trên là học phần phải học lại, tỷ lệ là {k}/{t} × 100 = **{fmt(pct.quantize(Decimal("0.01")))}%**, '+('vượt' if hit else 'không vượt')+f' {fmt(limit)}%. '+('Nếu CPA toàn khóa thuộc Giỏi hoặc Xuất sắc, căn cứ tín chỉ này làm hạ một hạng.' if hit else 'Riêng căn cứ tín chỉ này không làm hạ hạng.')+' Cần tính toàn bộ học phần phải học lại; không tự đồng nhất mọi lần thi trượt với học lại.')
        if hit and actual in ('gioi','xuat sac'):
            lines.append('Theo riêng giả định này, hạng sau khi hạ một bậc là **'+('Giỏi' if actual=='xuat sac' else 'Khá')+'**, nếu đã đáp ứng các điều kiện tốt nghiệp.')
    elif 'retake' in st:lines.append(f'Đã có {st["retake"]} tín chỉ giả định phải học lại. Cần tổng tín chỉ toàn CTĐT để tính tỷ lệ.')
    elif 'total' in st:lines.append(f'Đã có tổng {st["total"]} tín chỉ. Cần tổng tín chỉ các học phần phải học lại.')
    lines.append(f'Căn cứ khoản 5 và 7 Điều 47: hạng Giỏi hoặc Xuất sắc bị hạ một hạng khi học lại vượt {fmt(Decimal(threshold[1].replace(chr(44),chr(46))))}% tổng tín chỉ CTĐT hoặc kỷ luật từ mức cảnh cáo trở lên. Đây là mô phỏng theo dữ kiện bạn cung cấp; còn phải đáp ứng các điều kiện tốt nghiệp khác.')
    return out('\n\n'.join(lines),[c5,c7],'graduation_scenario',scope,st)
