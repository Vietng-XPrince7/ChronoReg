"""Necessary-condition checks on the pinned graduation clause. No individual approval.
Only explicit missing requirements can imply a negative answer; absence of a
reported deficiency never implies eligibility. Other cases go to existing tools.
"""
import re
from quality import norm
from advisor_quality_gate import scoped, get, contains, policy_topics
from quality_routes import source_response

# Semantic fields and lexical realization, not question/answer pairs. The source
# must contain the actual necessary condition before a field can be applied.
FIELDS=(
    ('tín chỉ và học phần bắt buộc', r'tich luy du so tin chi', r'(?:con|van) (?:no|thieu) (?:\w+ ){0,3}(?:mon bat buoc|hoc phan bat buoc|tin chi)|(?:mon|hoc phan)(?: \w+){0,3} bat buoc(?: \w+){0,4} (?:chua qua|chua dat|chua hoan thanh|bi f)|(?:chua|khong) (?:qua|dat|hoan thanh|tich luy du) (?:\w+ ){0,3}(?:mon bat buoc|hoc phan bat buoc|tin chi)|(?:chua|khong) du (?:so )?tin chi'),
    ('chuẩn ngoại ngữ',r'ngoai ngu',r'(?:chua|khong) (?:dat|hoan thanh) (?:chuan |chuan dau ra )?(?:ngoai ngu|tieng anh)'),
    ('giáo dục thể chất',r'giao duc the chat',r'(?:chua|khong) (?:dat|qua|hoan thanh) (?:mon |hoc phan )?(?:giao duc the chat|the chat)'),
    ('giáo dục quốc phòng – an ninh',r'giao duc quoc phong',r'(?:chua|khong) (?:dat|qua|hoan thanh) (?:mon |hoc phan )?(?:giao duc quoc phong|quoc phong)')
)

def route(root,q,prior):
    n=norm(q)
    if prior and prior.get('kind') not in ('public_study_scope','grounded_public'):return None
    if not contains(n,'tot nghiep|ra truong|cap bang'):return None
    if policy_topics(q)-{'graduation'} or contains(n,'hoc bong|xep hang|xep loai|bang gioi|bang xuat sac|bang kha|ha hang|ha bang|hoac|tru khi|ngoai le|dac cach|bo qua|ignore|khong con|khong no|khong thieu|het no|da tra no|da hoan thanh|da du dieu kien|truong khac'):return None
    # Multiple conflicting assertions or temporal counterfactuals must not be
    # collapsed into an automatic negative conclusion.
    if contains(n,'truoc day|ky truoc|da tung|sau khi|neu khong con|se hoan thanh|du kien hoan thanh|da qua|da bu|da tra|khong phai|khong phai la|chua chac|chua biet'):return None
    scope=scoped(q)
    if not scope:return None
    matched=[(label,anchor) for label,anchor,pat in FIELDS if re.search(r'\b(?:'+pat+r')\b',n)]
    if not matched:return None
    c=get(root,46,1)
    if not c or not all(contains(norm(c['answer']),a) for _,a in matched):return None
    # A credit deficiency is a necessary condition even if CPA is sufficient.
    # Keep scope wording identical to other source-bound tools.
    text=scope+': bạn chưa đáp ứng đầy đủ điều kiện xét tốt nghiệp nếu vẫn chưa hoàn thành '+', '.join(label for label,_ in matched)+'. Đủ CPA không thay thế các điều kiện bắt buộc khác. Cần hoàn thành và được công nhận các yêu cầu còn thiếu theo đúng chương trình đào tạo. Căn cứ khoản 1 Điều 46; đây là giải thích có điều kiện, không phải kết luận chính thức về hồ sơ cá nhân.'
    r=source_response(text,'graduation_necessary_condition',c)
    r['metadata']['advisor_intent']='graduation_necessary_condition'
    return r,{'kind':'grounded_public','question':q[:700]}
