"""Read matching curriculum rows directly, with unchanged source verification."""
import re
from quality import norm
from advisor_curriculum_overview import grouped_rows,direction_matches
from advisor_course_reference import eligible,excluded

def catalog(root):
    from advisor_course_reference import catalog as load
    return load(root)

def read_source(*args,**kwargs):
    from advisor_course_reference import read_source as load
    return load(*args,**kwargs)
from advisor_source_precision import public_result,src,PROGRAMS

def has_comparison(n):return bool(re.search(r"\b(?:so sanh|phan van|khac nhau|lua chon|nen lam|nen chon|nen hoc)\b",n))

def focused(root,p,y,q,kind):
    try:
        cat=catalog(root);ex=cat.get('owner_excluded_documents',[])
        if not isinstance(ex,list) or any(not isinstance(x,dict) for x in ex):return None
        rs=[r for r in cat['records'] if ('mmtttdl' if r.get('program_identifier')=='mmtthdl' else r.get('program_identifier'))==p and r.get('content_kind') in ('curriculum','curriculum_content') and eligible(r,y) and not excluded(r,ex)]
        outputs=[];sources=[];n=norm(q)
        for r in rs:
            rel=r['content_path'];t,h=read_source(root,rel,r['content_sha256'],r['doc_id']);rows=grouped_rows(t,r['collection']=='official_uet_extractions')
            if kind=='direction':
                matched=direction_matches(q,rows) or []
            elif kind=='thesis':
                matched=[(g,v) for g,v in rows if re.search(r'\b(?:khoa luan|do an tot nghiep|thuc tap|graduation thesis|internship|capstone)\b',norm(g+' '+v['name_excerpt']))]
                if re.search(r'\b(?:khong lam khoa luan|khong lam do an|thay the khoa luan|phuong an thay the)\b',n):
                    matched=[(g,v) for g,v in matched if re.search(r'\bthay the\b',norm(g))]
            else:
                terms=(r'co so du lieu|du lieu lon|quan ly du lieu|kho du lieu|tich hop|phan tan|database|data warehouse|data mining|khai pha du lieu|lap trinh|distributed' if re.search(r'ky su du lieu|data engineer|du lieu lon|big data',n) else r'hoc may|hoc sau|tri tue nhan tao|machine learning|deep learning|xu ly ngon ngu|nhan dang|thi giac|thong ke|xac suat' if re.search(r'theo ai|lam ai|theo tri tue nhan tao',n) else r'he thong nhung|embedded|vi dieu khien|iot|firmware|lap trinh he thong|kien truc may tinh')
                if re.search(r'business analyst',n):terms=r'phan tich (?:kinh doanh|du lieu|yeu cau|thiet ke)|he thong thong tin|co so du lieu|database|business analysis|business intelligence|quan ly du an|thong ke'
                matched=[(g,v) for g,v in rows if re.search(terms,norm(v['name_excerpt']))][:8]
                if re.search(r'ky su du lieu|data engineer|du lieu lon|big data',n):
                    # Use verified course names, rank by skill relevance, not a broad programming substring.
                    skills=(('co so du lieu|database|he quan tri co so du lieu','nền tảng lưu trữ và truy vấn dữ liệu'),('du lieu lon|big ?data|kho du lieu|data warehouse|tich hop (?:dich vu|du lieu)|he thong phan tan|xu ly phan tan|distributed systems|distributed data','xử lý, tích hợp hoặc lưu trữ dữ liệu ở quy mô lớn'),('khai pha du lieu|data mining','hiểu nhu cầu phân tích và chất lượng dữ liệu'),('nhap mon lap trinh|introduction to programming|lap trinh nang cao|advanced programming|lap trinh huong doi tuong|object oriented programming','nền tảng viết và duy trì chương trình xử lý dữ liệu'))
                    ranked=[]
                    for g,v in rows:
                        skill=next(((i,reason) for i,(pat,reason) in enumerate(skills) if re.search(pat,norm(v['name_excerpt']))),None)
                        if skill is not None:ranked.append((skill[0],g,v,skill[1]))
                    ranked.sort(key=lambda x:x[0]);matched=[(g,dict(v,career_reason=why)) for _,g,v,why in ranked[:8]]
            if not matched:continue
            seen=set();lines=[]
            for g,v in matched:
                key=(g,v['code'],v['name_excerpt'],v['credits'])
                if key in seen:continue
                seen.add(key);lines.append(f"- {v['name_excerpt']} ({v['code'] or 'không ghi mã'}, {v['credits']} tín chỉ) — "+(v['career_reason'] if 'career_reason' in v else g))
            outputs.append('\n'.join(lines));sources.append(dict(src(rel,h),source_url=r.get('source_url')))
        if not sources:return None
        from advisor_student_dialogue import label
        title=f"Ngành {label(p)} QH-{y}:"
        extra='\n\nĐây là gợi ý định hướng dựa trên tên học phần, không phải thứ tự bắt buộc. Nên hoàn thành nền tảng lập trình và cơ sở dữ liệu trước, sau đó học các môn chuyên sâu phù hợp; kiểm tra điều kiện tiên quyết và nhóm tự chọn trước khi đăng ký.' if kind=='career' else '\n\nCác học phần thay thế khóa luận, nếu có, thuộc phương án riêng; không cộng cả hai phương án.' if kind=='thesis' else ''
        if kind=='career' and re.search(r'business analyst|embedded engineer|ky su he thong nhung',n):
            extra='\n\nGợi ý tự học (không phải yêu cầu bắt buộc của trường): '+('luyện thu thập yêu cầu, mô hình hóa quy trình, SQL và trình bày chỉ số; làm một dự án phân tích nghiệp vụ có tài liệu yêu cầu và tiêu chí nghiệm thu.' if 'business analyst' in n else 'luyện C/C++, điện tử số, vi điều khiển và giao tiếp ngoại vi; làm một dự án firmware nhỏ và kiểm thử trên thiết bị.')+' Kiểm tra nhóm tự chọn, tiên quyết và lịch mở lớp trước khi chọn học phần. Không bảo đảm việc làm.'
        if kind=='thesis' and has_comparison(n):extra+='\n\nVề lựa chọn: khóa luận phù hợp nếu bạn muốn nghiên cứu sâu một đề tài; phương án học phần thay thế phù hợp nếu bạn muốn tích lũy kiến thức hoặc thực hành qua các môn/dự án. Đây là gợi ý, cần đối chiếu điều kiện của trường và CTĐT để biết có được chọn phương án nào.'
        result,_=public_result(title+'\n\n'+'\n\n'.join(outputs)+extra,sources,'curriculum_focused_'+kind);result['metadata']['inference_source']='deterministic_curriculum_catalog';return result
    except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):return None
