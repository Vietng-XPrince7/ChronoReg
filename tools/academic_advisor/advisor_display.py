"""Presentation only. Preserve evidence, metadata, applicability, missing facts and gates."""
import re
from advisor_source_quality import repair_words,date_separator

# Exact generated boilerplate, not arbitrary sentences from sources or model output.
REPLACE={
 'Các nội dung đối chiếu được trong tài liệu lưu trữ (chưa xác nhận đầy đủ mọi điều kiện áp dụng):':'Thông tin từ tài liệu:',
 'Các nội dung trên là phần nguồn đọc được, chưa xác nhận đủ mọi mục của câu hỏi. Không suy diễn ô trống hoặc điều kiện chưa rõ.':'',
 'Gợi ý học tập (kiến thức nền, không phải quy định của trường)':'Gợi ý học tập',
 'Gợi ý vận dụng (kiến thức nền, không phải quy định của trường)':'Gợi ý vận dụng',
 'Thông tin mang tính kiến thức và tư vấn chung, không trích từ kho quy định UET.':'',
 ' Đây là bản lưu, chưa xác nhận toàn bộ chương trình hay hiệu lực.':'',
 'Theo bản lưu, chưa xác nhận hiệu lực hoặc độ đầy đủ; bảng OCR có thể thiếu tên/dòng. Không cộng tất cả môn tự chọn hoặc môn điều kiện vào tổng tích lũy.':'',
 'Cần đối chiếu quy chế và thông báo UET áp dụng đúng khóa; không phải quyết định học vụ cá nhân.':'',
 'Cần xác nhận quy chế áp dụng đúng khóa.':'',
 'Cần xác nhận văn bản áp dụng đúng khóa.':'',
 'Đối chiếu QĐ 3626 năm 2022; cần xác nhận phạm vi áp dụng theo khóa.':'',
 'Cần đối chiếu phạm vi khóa và hướng dẫn của đơn vị đào tạo. Đây là nội dung quy chế, không phải quyết định cho một hồ sơ cụ thể.':'',
 'Theo bản lưu; không xác nhận đủ điều kiện hoặc trúng tuyển cá nhân.':'',
 'Đây là thông tin của bản lưu, không phải kết quả xét tuyển cá nhân.':'',
 'Đây là gợi ý học tập, chưa phải lịch đăng ký chính thức.':'',
 'Các nguồn lưu trữ chỉ dùng tham khảo; chưa xác nhận đầy đủ hiệu lực và phạm vi áp dụng.':'',
 'Đây là định mức theo đơn vị ghi trong văn bản, không phải lịch thu tiền hay số tiền thực tế phải nộp trong một kỳ.':'Đơn vị tính theo bảng định mức.',
 ' (Advisor snapshot)':'',
 'Dạ cô, em chưa tìm được bằng chứng đủ liên quan và đúng phạm vi để trả lời chắc chắn. Em không muốn đưa cô một đoạn tài liệu không đúng yêu cầu. Cô có thể cho em thêm tên quy định, khóa hoặc năm học nếu có.':'Bạn cho mình biết thêm ngành, khóa hoặc nội dung cụ thể cần tra cứu nhé.',
 'Dạ cô, em chưa tổng hợp được câu trả lời đủ căn cứ cho câu hỏi này. Em không đưa các đoạn tài liệu rời rạc hoặc chưa rõ phạm vi thay cho câu trả lời.':'Mình chưa tìm được thông tin phù hợp. Bạn nói rõ thêm nội dung cần hỏi nhé.',
 'Model cục bộ chưa tạo được lời giải thích hoặc tư vấn đạt kiểm tra chất lượng. Mình chưa thể trả lời đáng tin cậy cho yêu cầu này.':'Mình chưa có câu trả lời đáng tin cậy cho câu hỏi này. Bạn thử nêu cụ thể phần cần hỗ trợ nhé.',
}

def present(result):
    if result.get('routing',{}).get('risk_tier')=='RED':return result
    a=result.get('answer')
    if not isinstance(a,str):return result
    prefixed=a.startswith('Dạ cô,')
    a=re.sub(r'(?m)^Dạ cô,\s*','',a)
    a=re.sub(r'(?im)^cô có thể bắt đầu từ một đề tài nhỏ', 'Bạn có thể bắt đầu từ một đề tài nhỏ',a)
    if result.get('metadata',{}).get('engine_mode')=='ADVISOR_SIMULATION':
        a=re.sub(r'(?m)^Cô có thể dùng kết quả','Bạn có thể dùng kết quả',a)
    # Never modify quotations/source evidence objects. Restrict replacements to generated
    # paragraph/heading boundaries or precisely known boilerplate suffixes.
    for old,new in REPLACE.items():
        if not new and any(w in old for w in ('chưa xác nhận','Cần xác nhận','Cần đối chiếu','không phải','không xác nhận','không trích','Đối chiếu QĐ','chưa phải','Không suy diễn')):
            continue  # preserve applicability and uncertainty in user-visible text
        old=old.removeprefix('Dạ cô, ')
        if old.startswith(' ') or old.startswith(' (') or old.startswith('Gợi ý'):
            a=a.replace(old,new)
        else:
            a=re.sub(r'(?m)(^|(?<=\n))'+re.escape(old)+r'(?=\s*$|\n)',lambda m:m[1]+new,a)
            # Known generated final sentence can share a paragraph with substantive facts.
            if old.startswith(('Cần xác nhận','Đây là gợi ý','Đây là định mức')) and a.endswith(old):a=a[:-len(old)].rstrip()+((' '+new) if new else '')
    # Neutral address, without changing quotations or named identities.
    a=date_separator(repair_words(re.sub(r'\n{3,}','\n\n',a).strip()))
    a=a.replace(' ÷ ',' – ')
    a=re.sub(r'\\([+_.&*-])',r'\1',a)
    a=re.sub(r'(?m)^Dạ cô,\s*','',a)
    a=a.replace('Cô có thể hướng dẫn sinh viên','Bạn có thể').replace('cô có thể hướng dẫn sinh viên','bạn có thể').replace('Cô cho em biết','Bạn cho mình biết').replace('Em không thể đưa ra','Mình không thể đưa ra')
    a=a.replace('Bộ phân tích ngữ nghĩa chưa xác minh được yêu cầu hoặc nguồn. Em chưa dùng kết quả không chắc chắn; cô nêu lại dữ kiện cần tra.','Mình chưa có căn cứ để trả lời chắc chắn. Bạn có thể hỏi rõ hơn về thông tin cần tra cứu.')
    a=re.sub(r'(?im)^Bộ phân tích ngữ nghĩa chưa xác minh được yêu cầu hoặc nguồn\.[^\n]*$', 'Mình chưa có đủ căn cứ để trả lời chắc chắn. Bạn có thể nêu rõ thông tin cần tra cứu.',a)
    a=re.sub(r'(?m)^Thầy/bạn có thể rút học phần','Bạn có thể rút học phần',a)
    a=a.replace('Cô có thể nêu rõ thông tin cần tra cứu.','Bạn có thể nêu rõ thông tin cần tra cứu.')
    a=re.sub(r'(?m)^thông tin tuyển sinh','Thông tin tuyển sinh',a)
    if prefixed and a and a[0].islower():a=a[0].upper()+a[1:]
    m=result.get('metadata',{})
    if m.get('advisor_intent')=='structured_public_reference' and m.get('grounded_retrieval',{}).get('reference_kind') in ('selected_reference','table_reference'):
        from quality import norm
        q=norm(result.get('question',''))
        if not re.search(r'\b(?:trich nguyen van|trich dan|xem nguyen van|xem doan nguon|trich dieu khoan)\b',q):
            a='Mình chưa tìm được thông tin đủ đúng trọng tâm để trả lời chắc chắn. Các đoạn nguồn tham khảo được giữ riêng bên dưới, chưa phải đáp án đã xác minh.'
            m['answer_completeness']='not_resolved'
    if a:result['answer']=a
    return result
