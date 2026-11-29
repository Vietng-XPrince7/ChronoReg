"""Scope-first public advisor tools. No private records, model claims or source overrides."""
import re
from datetime import date
from quality import norm
from advisor_source_precision import programs,PROGRAMS
from advisor_student_dialogue import valid_scope,scope_ctx,reply,label,has
from advisor_knowledge_use import PRIVATE,UNSAFE
from reference_knowledge import cohort_request

def route(root,q,prior):
    n=norm(q)
    if not 5<=len(q)<=700 or PRIVATE.search(n) or UNSAFE.search(n) or re.search(r'https?://|\S+@\S+|[<>]',q):return None
    if prior.get('kind') in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent'):return None
    if has(n,'hutech|ulis|uit|bach khoa|truong khac') and has(n,'quy che|hoc phi|hoc bong|tot nghiep|tuyen sinh|ctdt'):
        return reply('Kho tri thức này dành cho UET. Mình không có quy chế đã đối chiếu của trường khác để khẳng định giống hay khác. Bạn cần xem văn bản chính thức của từng trường.','external_institution_scope')
    if has(n,'uet') and (has(n,'hoc phi|muc thu') or has(n,'dong') and has(n,'moi nam|moi ky')) and any(int(y)>2026 for y in re.findall(r'\b20\d{2}\b',norm(re.sub(r'(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)',lambda m:m[1] if int(m[2])==int(m[1])+1 else m[0],q)))):
        return reply('Không thể khẳng định mức thu đó. Kho định mức hiện chỉ đến năm học 2026–2027; chưa có văn bản chính thức trong kho cho năm tương lai được hỏi.','future_fee_scope')
    if has(n,'thac si|tien si|clc|nhat ban|truong khac'):return None
    named=programs(q); y=cohort_request(q); old=valid_scope(prior)
    # Direct verified semester intervals precede broad aliases and generic retrieval.
    # Retain the original question and do not transform an explicit single semester.
    if not prior and has(n,'hoc ky|ky he|ky phu'):
        from advisor_document_overview import calendar_overview,public_scope
        if public_scope(q):
            try:interval=calendar_overview(root,q)
            except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):interval=None
            if interval:return interval
    # Distinguish program learning outcomes from general graduation eligibility.
    group='ky nang' if has(n,'ky nang|ki nang') else 'tu chu' if has(n,'tu chu|trach nhiem') else None
    outcome=group and ((named and has(n,'tot nghiep|chuan dau ra|cdr|plo')) or (old and prior.get('focus')=='outcomes' and re.match(r'^(?:con|the|vay)\b',n)))
    if outcome and not has(n,'chung chi|vstep|ielts|toefl|cap nhat|mien|hoc bong|hoc phi|cpa|gpa|dieu kien tot nghiep|du dieu kien|so sanh|tuong duong|ap dung|hieu luc'):
        if len(named)>1:return None
        p=next(iter(named),None) or (prior['program'] if old else None)
        y=y or (prior['cohort'] if old and prior['program']==p else None)
        if not p or not y:return reply('Bạn muốn xem chuẩn đầu ra ngành nào, khóa nào?','academic_scope_question')
        ctx=scope_ctx(p,y);ctx['focus']='outcomes'
        from advisor_public_sections import outcomes_v2
        try:found=outcomes_v2(root,f'Chuẩn đầu ra ngành {PROGRAMS[p][0]} QH-{y}')
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):found=None
        if not found:return reply(f'Mình chưa đọc được chuẩn đầu ra đúng ngành {label(p)} QH-{y}; không thay bằng quy định tốt nghiệp chung.','academic_scope_unavailable',ctx)
        r,_=found
        blocks=re.findall(r'(?ms)^\*\*(CĐR[^\n]+)\*\*\n(.*?)(?=\n\n|\Z)',r['answer'])
        pick=[(h,t) for h,t in blocks if group in norm(h).replace('ki nang','ky nang')]
        if len(pick)==1:r['answer']=f'Ngành {label(p)} QH-{y}, theo bản chuẩn đầu ra lưu trữ:\n\n**{pick[0][0]}**\n{pick[0][1]}\n\nChưa xác minh độc lập hiệu lực của bản lưu.'
        return r,ctx
    from advisor_course_reference import CODE,lookup,relation_lookup
    codes={m.group().upper() for m in CODE.finditer(q)}
    if (len(codes)==2 or (not codes and has(n,'hai mon|hai hoc phan') and has(n,'trung ten|cung ten|giong ten') and has(n,'khac ma'))) and has(n,'tuong duong|quy doi|thay the') and not has(n,'hoc phi|hoc bong|cpa|gpa|dang ky'):
        return reply('Không thể kết luận hai mã học phần tương đương chính thức chỉ vì tên hoặc nội dung tương tự. Cần bảng đối sánh hoặc quyết định công nhận tương đương của trường áp dụng đúng ngành, khóa. Mình chưa xác minh được căn cứ đó cho trường hợp bạn nêu.','course_equivalence_unverified',prior if old else None)
    # A forward prerequisite query with one explicit code must never include
    # reverse-dependency hits. Resolve scope before calling the existing reader.
    if len(codes)==1 and has(n,'tien quyet') and not has(n,'song hanh|so sanh|tuong duong|hoc lai|hoc phi|hoc bong|cpa|gpa|dang ky|thay the|du dieu kien|quy che|quy dinh|nam hoc|khong phai|khong hoi|chuoi|sau khi|phai hoc truoc mon nao|lam tien quyet|nhung mon|cac mon|nhung hoc phan|cac hoc phan|va mon|hoac mon'):
        code=next(iter(codes)); code_n=norm(code)
        forward=bool(re.search(r'\b'+re.escape(code_n)+r'\s+(?:co (?:hoc phan |mon )?tien quyet|(?:hoc phan |mon )?tien quyet|can hoc (?:mon nao )?truoc)\b',n))
        if forward:
            if not named and old:named={prior['program']}
            if not y and old and named=={prior['program']}:y=prior['cohort']
            years=set(re.findall(r'\b20\d{2}\b',n))|{str(1955+int(k)) for k in re.findall(r'\bk(6[7-9]|7[01])\b',n)}
            if len(named)==1 and y and len(years)<=1:
                p=next(iter(named));ctx=scope_ctx(p,y)
                try:found=relation_lookup(root,f'Học phần {code} ngành {PROGRAMS[p][0]} QH-{y} tiên quyết là gì?')
                except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):found=None
                if found:
                    r=found[0];r['answer']=r['answer'].replace('ngành được hỏi',f'ngành {label(p)}');return r,ctx
                return reply(f'Mình chưa xác minh được học phần tiên quyết của {code} trong CTĐT ngành {label(p)} QH-{y}.','course_scope_unavailable',ctx)
    # Exact code is a distinct lookup key, never a fuzzy prerequisite hit.
    credits=has(n,'tin chi|tc');identity=has(n,'ten gi|ten la gi|mon gi|ten hoc phan|hoc phan nao|mon nao|ten mon')
    if len(codes)==1 and (credits or identity) and not has(n,'tien quyet|tuong duong|hoc lai|hoc phi|cpa|gpa|hoc bong|so sanh|dang ky|thay the|bat buoc|tu chon|hoc ky|con no|con thieu|da tich luy|tot nghiep|quy che|quy dinh|dieu kien|thac si|tien si'):
        if not named and old:named={prior['program']}
        if not y and old and named=={prior['program']}:y=prior['cohort']
        if len(named)!=1 or not y or has(n,'nam hoc|chuong trinh chuan quoc te|chuyen nganh|khong phai|khong hoi|va mon|hoac mon'):return None
        if len(set(re.findall(r'\b20\d{2}\b',n))|{str(1955+int(k)) for k in re.findall(r'\bk(6[7-9]|7[01])\b',n)})>1:return None
        p=next(iter(named));code=next(iter(codes))
        try:found=lookup(root,f'Học phần {code} ngành {PROGRAMS[p][0]} QH-{y} tên và bao nhiêu tín chỉ?') if credits else relation_lookup(root,f'Học phần {code} ngành {PROGRAMS[p][0]} QH-{y} có bao nhiêu tín chỉ?')
        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):found=None
        if found:
            r=found[0]
            r["answer"]=r["answer"].replace("ngành được hỏi",f"ngành {label(p)}")
            return r,scope_ctx(p,y)
        # Distinguish missing evidence from a nonexistent course.
        # Existing reviewed exact-code route may have a separate source.
        from reviewed_sources import route as guard
        try:other=guard(f"Học phần {code} ngành {PROGRAMS[p][0]} khóa {y} có bao nhiêu tín chỉ?",{},root)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):other=None
        if other:return other
        return reply(f"Mình chưa tìm được dòng học phần {code} trong dữ liệu CTĐT ngành {label(p)} QH-{y}. Chưa thể xác nhận tên hoặc số tín chỉ.","course_scope_unavailable",scope_ctx(p,y))
    # A date-based validity calculation requires the rule from the correct source.
    dates=re.findall(r'(?<!\d)(\d{1,2})[/-](\d{1,2})[/-](20\d{2})(?!\d)',q)
    if len(dates)==2 and has(n,'hsa') and has(n,'thoi han|con han|het han') and has(n,'thi|du thi') and not has(n,'sat|ielts|toefl|hoc phi|hoc bong|diem chuan'):
        try:
            start,end=[date(int(y),int(m),int(d)) for d,m,y in dates]
            if end<start:return reply('Ngày đối chiếu phải không sớm hơn ngày thi. Bạn kiểm tra lại hai ngày nhé.','admission_date_invalid')
            if end.year!=2026:return None
            from advisor_section_lookup import admission
            found=admission(root,'Thời hạn sử dụng HSA xét tuyển UET năm 2026?')
            if found and '2 nam ke tu ngay thi' in norm(found[0]['answer']):
                try:expiry=start.replace(year=start.year+2)
                except ValueError:return reply('Ngày thi rơi vào 29/2; cần xác nhận cách tính hạn theo văn bản áp dụng.','admission_date_clarification')
                r,ctx=found;fmt=lambda d:d.strftime('%d/%m/%Y')
                status='đã vượt thời hạn' if end>expiry else 'chưa vượt thời hạn' if end<expiry else 'đúng mốc hai năm; cần xác nhận cách tính ngày cuối'
                r['answer']=f'Ngày thi {fmt(start)}, mốc hai năm là {fmt(expiry)}. Ngày {fmt(end)} {status}.\n\n'+r['answer'].replace('Đối chiếu ngày thi cụ thể với thời hạn sử dụng tại đợt xét tuyển; chỉ biết năm thi chưa đủ để xác nhận kết quả còn hạn.','Đây chỉ là kiểm tra thời hạn, không xác nhận đủ điều kiện xét tuyển.')
                return r,ctx
        except (OSError,ValueError,KeyError,TypeError,AttributeError):pass
        return reply('Chưa xác minh được quy định thời hạn HSA đúng đợt tuyển sinh; không dùng văn bản sau đại học thay thế.','admission_date_unverified')
    if has(n,'hsa|sat') and has(n,'thoi han|han su dung') and not dates and set(re.findall(r'\b20\d{2}\b',n))=={'2026'} and not has(n,'thac si|tien si|hoc phi|hoc bong|diem chuan|chi tieu|so sanh|ielts|toefl|quy doi'):
        from advisor_section_lookup import admission
        methods=' và '.join(x.upper() for x in ('hsa','sat') if has(n,x))
        try:found=admission(root,f'Thời hạn sử dụng {methods} xét tuyển UET năm 2026?')
        except (OSError,ValueError,KeyError,TypeError,AttributeError):found=None
        if found:return found
        return reply('Mình chưa xác minh được thời hạn sử dụng trong thông tin tuyển sinh năm 2026.','admission_date_unverified')
    if has(n,'hoc bong|kkht') and has(n,'ky cuoi|hoc ky cuoi') and has(n,'chac chan|dam bao|co chac') and not has(n,'hoc phi|bao nhieu tien|dinh muc'):
        return reply('Không thể khẳng định chắc chắn được nhận học bổng chỉ từ số tín chỉ. Cần đối chiếu quy định và thông báo xét học bổng đúng năm học, kết quả học tập/rèn luyện và số suất. Bạn đang hỏi năm học nào?','scholarship_scope_question')
    # Distinguish general terminology from a verified institutional definition.
    if has(n,'tien quyet') and has(n,'song hanh') and has(n,'khac nhau|phan biet|so sanh') and not has(n,'hoc phi|hoc bong|cpa|gpa|ma hoc phan|dang ky duoc|du dieu kien|tuong duong'):
        from advisor_student_dialogue import verified_clause
        c=verified_clause(root,5,2)
        a='Học phần tiên quyết cần được tích lũy trước khi học môn tiếp theo. Học phần song hành, theo cách hiểu thông thường, là môn có thể học đồng thời theo điều kiện của chương trình. Hai khái niệm khác nhau ở thứ tự học. '
        if c and 'phai tich luy truoc' in norm(c['answer']):
            from quality_routes import source_response
            r=source_response(a+'Điểm d khoản 2 Điều 5 QĐ 3626 nêu yêu cầu tiên quyết; điều khoản này chưa xác nhận điều kiện song hành tại UET. Cần kiểm tra đề cương và quy định đăng ký của từng môn.','course_relation_comparison',c);return r,{}
        return reply(a+'Mình chưa xác minh được điều khoản áp dụng tại UET cho hai loại học phần này.','course_relation_general')
    # Bounded study plans; recommendations are not official university requirements.
    weeks=re.findall(r'\b(\d{1,2}) tuan\b',n)
    if len(named)==1 and (y or old) and len(weeks)==1 and 1<=int(weeks[0])<=12 and has(n,'ke hoach|lo trinh') and has(n,'tu hoc|tu bo sung') and has(n,'du lieu lon|big data|ky su du lieu|data engineer') and has(n,'ctdt|chuong trinh dao tao|mon') and not has(n,'hoc phi|hoc bong|cpa|gpa|dieu kien dang ky|quy che'):
        p=next(iter(named));y=y or (prior['cohort'] if old and prior['program']==p else None)
        if not y:return reply('Bạn học khóa tuyển sinh nào để mình chọn đúng CTĐT?','academic_scope_question')
        from advisor_curriculum_focused import focused
        found=focused(root,p,y,q,'career');ctx=scope_ctx(p,y)
        if not found:return reply('Mình chưa đọc được học phần phù hợp trong CTĐT đúng ngành, khóa. Bạn có thể tự luyện SQL và Python; chưa thể gắn các kỹ năng này với môn cụ thể của trường.','academic_scope_unavailable',ctx)
        stages=[('SQL và mô hình dữ liệu','Thiết kế bảng, truy vấn JOIN và kiểm tra khóa trùng.'),('Python và ETL','Đọc CSV, làm sạch, nạp dữ liệu, ghi log lỗi.'),('Xử lý dữ liệu lớn','Chia dữ liệu thành lô, thử xử lý trên tập nhỏ và đo thời gian.'),('Dự án tích hợp','Tạo pipeline tái lập, kiểm tra số bản ghi, viết README và biểu đồ kết quả.')]
        w=int(weeks[0]);lines=[]
        for i,(title,task) in enumerate(stages):
            start=i*w//4+1;end=(i+1)*w//4
            period=(f'Tuần {start}–{end}' if start<end else f'Tuần {start}') if start<=end else None
            if w<4:period=f'Chặng {i+1} (trong {w} tuần)'
            if period:lines.append(f'- **{period} — {title}:** {task}')
        found['answer']+='\n\n**Kế hoạch tự học (gợi ý, không phải môn học hay lịch chính thức của trường)**\n'+'\n'.join(lines)+'\n\nĐánh giá bằng pipeline chạy lại được, kiểm tra dữ liệu đầu vào/đầu ra và ghi rõ lỗi còn tồn tại.'
        found['metadata']['advisor_intent']='curriculum_learning_plan';return found,ctx
    if len(weeks)==1 and 1<=int(weeks[0])<=8 and has(n,'du an|do an') and has(n,'phan tich du lieu|data analysis') and has(n,'python') and has(n,'de tai|phuong an|goi y') and not has(n,'uet|ctdt|quy che|hoc phi|hoc bong|cham diem|diem so'):
        w=int(weeks[0]);return reply(f'**Hai đề tài phân tích dữ liệu bằng Python trong {w} tuần** (gợi ý tự học):\n\n1. Phân tích chi tiêu từ dữ liệu CSV giả lập: làm sạch, phân nhóm theo tháng và loại chi tiêu, vẽ biểu đồ. Đầu ra: notebook, bảng tổng hợp và báo cáo ngắn. Tiêu chí: tổng tiền khớp dữ liệu gốc, không đếm trùng, kết luận có căn cứ.\n2. Phân tích dữ liệu thời tiết công khai: kiểm tra giá trị thiếu, thống kê theo ngày/tháng, so sánh xu hướng. Đầu ra: notebook tái lập, biểu đồ có nhãn, README. Tiêu chí: kiểm tra đơn vị và dữ liệu thiếu, kết quả có thể chạy lại, nêu giới hạn của mẫu.\n\nDành khoảng nửa thời gian cho thu thập/làm sạch, phần còn lại cho phân tích, kiểm tra và trình bày; chọn một đề tài để hoàn thành trước.','learning_project_options')
    if len(named)==1 and has(n,'tim hieu|kham pha') and has(n,'chuong trinh|ctdt|nganh') and has(n,'hoi gi|bat dau tu dau|bat dau the nao') and not has(n,'hoc phi|hoc bong|quy che|tuyen sinh|dieu kien'):
        p=next(iter(named));return reply(f'Bạn có thể tìm hiểu ngành {label(p)} theo thứ tự: tổng tín chỉ và các khối kiến thức; môn nền tảng; định hướng chuyên sâu; thực tập và tốt nghiệp; cuối cùng là chuẩn đầu ra. Bạn muốn xem chương trình của khóa tuyển sinh nào?','curriculum_discovery_guidance',scope_ctx(p,y) if y else None)
    # General educational knowledge, not institutional rules. The named
    # concept has a verified mathematical example independent of model claims.
    if has(n,'ro ri du lieu|data leakage') and has(n,'chuan hoa|standardization|normalization|preprocessing') and has(n,'train|tap huan luyen') and has(n,'test|tap kiem tra') and not has(n,'uet|quy che|hoc phi|hoc bong'):
        if re.search(r'\d',q):return None  # Never replace user-supplied numbers with a fixed illustrative example.
        return reply('**Chia train/test trước khi chuẩn hóa để tập test không ảnh hưởng đến quá trình huấn luyện.**\n\nVí dụ: train có hai giá trị 2 và 4 (trung bình 3), test có giá trị 10. Nếu tính trung bình trên cả ba giá trị, ta thu được 16/3 ≈ 5,33; dữ liệu test đã ảnh hưởng đến tham số biến đổi của train.\n\nCách đúng: chia dữ liệu trước, chỉ fit bộ chuẩn hóa trên train (tính mean và standard deviation từ train), rồi dùng chính các tham số đó để transform cả train và test. Khi cross-validation, fit bộ chuẩn hóa riêng trong từng fold train. Không fit trên test. Đây là kiến thức học máy chung, không phải quy định của trường.','learning_data_leakage')
    # Explicit daily reading practice. The daily budget is computed, not guessed.
    days=re.findall(r'\b(\d{1,2}) ngay\b',n);mins=re.findall(r'\b(\d{1,3}) phut\b',n)
    if len(days)==len(mins)==1 and 3<=int(days[0])<=60 and 10<=int(mins[0])<=180 and has(n,'moi ngay') and has(n,'doc hieu|doc tai lieu') and has(n,'ghi nho|khong nho|nho lau|tieng anh') and has(n,'de xuat|ke hoach|luyen|goi y') and not has(n,'quy che|chuan dau ra|chung chi|tuyen sinh'):
        d,m=int(days[0]),int(mins[0]);a=m//5;b=m*2//5;c=m//5;e=m-a-b-c;split=max(1,d//3)
        return reply(f'**Lịch luyện {d} ngày, mỗi ngày {m} phút**\n\n- {a} phút: ôn lại ý chính từ hôm trước mà không nhìn tài liệu.\n- {b} phút: đọc một đoạn mới, đánh dấu từ khóa và câu chủ đề.\n- {c} phút: đóng tài liệu, viết tóm tắt bằng lời của bạn.\n- {e} phút: trả lời 3 câu hỏi tự kiểm tra, đối chiếu và ghi lỗi.\n\nNgày 1–{split}: đoạn ngắn, tập xác định ý chính. Ngày {split+1}–{d}: tăng dần độ khó, ôn cách quãng các đoạn cũ. Ngày cuối, làm lại một đoạn có độ khó tương đương ngày đầu. Ghi số câu đúng trên 3 và số ý nhớ đúng sau 24 giờ; so sánh kết quả đầu và cuối kỳ.','learning_reading_plan')
    # One deadline earlier, remaining subjects later. Use integer minutes and
    # equal remainder allocation. No assumptions about names or difficulty.
    if has(n,'on|on tap|on thi') and has(n,'phan bo|ke hoach') and has(n,'moi ngay') and len(mins)==1 and len(days)==2 and has(n,'ba mon|3 mon') and has(n,'mot mon|1 mon') and has(n,'hai mon|2 mon'):
        m=int(mins[0]);a,b=map(int,days)
        if 15<=m<=360 and 1<=a<b<=60:
            early=m*2//3;other=(m-early)//2;late=m-early-other
            return reply(f'Gọi môn thi sớm là A, hai môn còn lại là B và C.\n\n| Ngày | Môn A | Môn B | Môn C | Tổng |\n|---|---:|---:|---:|---:|\n| 1–{a} | {early} phút | {other} phút | {late} phút | {m} phút |\n| Sau khi thi A đến ngày {b} | 0 | {m//2} phút | {m-m//2} phút | {m} phút |\n\nƯu tiên A vì hạn thi gần hơn, nhưng vẫn ôn ngắn B và C để không quên. Sau khi thi A, chia thời gian cho hai môn còn lại; điều chỉnh theo phần yếu và lịch thi thực tế. Mỗi buổi nên tự làm bài, chữa lỗi rồi ôn lại các câu sai.','learning_deadline_plan')
    return None
