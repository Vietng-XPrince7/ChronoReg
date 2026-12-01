"""Short-lived, signed browser context. No transcript or student grades stored server-side.
Only explicit referents and a single prior public-year query may be resolved.
"""
import base64, hashlib, hmac, json, re, secrets, time, os
from quality import norm
from counseling import meeting_intent, open_support
from meeting_context import CURRENT, update_topics, continuation, standalone_format
from pydantic import BaseModel, Field

class AdvisorChatRequest(BaseModel):
    question: str = Field(min_length=1,max_length=4000)
    experience: str | None = None  # advisor UI opt-in; legacy API compatibility
    force_engine: str | None = None
    mssv: str | None = None
    context_token: str | None = Field(default=None,max_length=8000)

YEAR = re.compile(r'\bnăm(?:\s+học)?\s+(20\d{2})(?:\s*[-–—/]\s*(20\d{2}))?\b',re.I)
YEAR_FOLLOW = re.compile(r'^(?:còn|thế|vậy)\s+năm(?:\s+học)?\s+(20\d{2})(?:\s*[-–—/]\s*(20\d{2}))?\s*(?:thì sao|thế nào|như thế nào)?[\s?!.]*$',re.I)
REFERENT = re.compile(r'\b(?:em nay|em do|em ay|sinh vien nay|sinh vien do|sinh vien ay|ban nay|ban do|ban ay)\b')
OTHER_SCOPE = re.compile(r'\b(?:k6[5-9]|k7[01]|qh[- ]?20\d{2}|ca lop|toan lop|lop minh|lop toi|mssv|ma sinh vien|sinh vien khac|em khac|so sanh|nhung em|cac em|hai em|[0-9]{8})\b')
STUDENT_TASK = re.compile(r'\b(?:tu van|roadmap|lo trinh|ke hoach|gpa|cpa|diem|tin chi|hoc vuot|hoc bong|canh bao|bao luu|tot nghiep|chuyen nganh|rut hoc phan|mon no|hoc lai)\b')

def public_year(q):
    matches=list(YEAR.finditer(q))
    if len(matches)!=1:return None
    m=matches[0]; years=re.findall(r'\b20\d{2}\b',q)
    # Reject cohort, other years, personal and mixed comparison topics.
    if len(years)!=(2 if m.group(2) else 1) or (m.group(2) and int(m.group(2))!=int(m.group(1))+1):return None
    if re.search(r'\b(?:so sanh|so voi|thay doi|truoc day|qh|k6[5-9]|k7[01]|mssv|lop minh|sinh vien nay)\b',norm(q)):return None
    return m

class Context:
    def __init__(self, key=None, ttl=1800, clock=time.time):self.key=key or secrets.token_bytes(32);self.ttl=ttl;self.clock=clock
    def issue(self, data):
        raw=json.dumps({'exp':int(self.clock())+self.ttl,**data},ensure_ascii=False,separators=(',',':')).encode()
        payload=base64.urlsafe_b64encode(raw).decode().rstrip('=')
        sig=hmac.new(self.key,payload.encode(),hashlib.sha256).hexdigest()
        return payload+'.'+sig
    def read(self, token):
        if not token or len(token)>8000:return {}
        try:
            payload,sig=token.split('.',1)
            if not hmac.compare_digest(hmac.new(self.key,payload.encode(),hashlib.sha256).hexdigest(),sig):return {}
            data=json.loads(base64.urlsafe_b64decode(payload+'='*(-len(payload)%4)))
            if data['exp']<self.clock():return {}
            return data
        except (ValueError,TypeError,KeyError,UnicodeError):return {}

def resolve(question, explicit, previous, classified_id=None):
    """Returns effective query, student id, resolution kind. Never infer from broad 'it'."""
    q=question.strip(); n=norm(q)
    identified=explicit or classified_id
    if identified and not (previous.get('meeting') and str(identified)==previous.get('mssv') and continuation(q)):
        return q,identified,'explicit'
    if previous.get('kind')=='student' and previous.get('meeting') and continuation(q) and not OTHER_SCOPE.search(n):
        # Follow only a scoped reference, an explicit meeting reference, or a short
        # format request. Never attach unrelated public policy to a student.
        from counseling import EXCLUDE, DRAFT_TASK, REPORT_TASK, STUDENT_TASK as WORKFLOW_STUDENT
        if not (EXCLUDE.search(n) or DRAFT_TASK.search(n) or REPORT_TASK.search(n) or WORKFLOW_STUDENT.search(n)) and (REFERENT.search(n) or standalone_format(q) or re.search(r'\b(?:buoi gap do|buoi gap nay|buoi tu van do|buoi tu van nay)\b',n)):
            return q,previous['mssv'],'student_followup'
    if identified:return q,identified,'explicit'
    if REFERENT.search(n):
        if previous.get('kind')=='student' and (STUDENT_TASK.search(n) or meeting_intent(n) or open_support(n)) and not OTHER_SCOPE.search(n):
            return q,previous['mssv'],'student_followup'
        return q,None,'clarify_student'
    # Only explicitly referenced prior meeting, not arbitrary follow-up text.
    if re.search(r'\b(?:buoi gap do|buoi gap nay|buoi tu van do|buoi tu van nay)\b',n) and meeting_intent(n):
        if previous.get('kind')=='student' and not OTHER_SCOPE.search(n):return q,previous['mssv'],'student_followup'
        return q,None,'clarify_student'
    f=YEAR_FOLLOW.fullmatch(q)
    if f:
        old=previous.get('question','') if previous.get('kind')=='public_year' else ''
        m=public_year(old)
        if m and (not f.group(2) or int(f.group(2))==int(f.group(1))+1) and (bool(f.group(2))==bool(m.group(2))):
            new=f'năm học {f.group(1)}-{f.group(2)}' if f.group(2) else f'năm {f.group(1)}'
            return old[:m.start()]+new+old[m.end():],None,'year_followup'
        return q,None,'clarify_year'
    return q,None,'new'

def next_context(question,result,prior=None):
    routing=result.get('routing') or {};meta=result.get('metadata') or {}
    if routing.get('risk_tier')=='RED' or routing.get('actual_engine_used') in ('safety_gate_red','meta_greeting'):return {}
    entities=meta.get('advisor_entities') or {};sid=entities.get('mssv')
    if meta.get('advisor_category')=='STUDENT_STATUS' and meta.get('advisor_intent')!='scope_clarification' and meta.get('workflow_tools')!=['scope_check'] and sid and meta.get('roadmap') and re.fullmatch(r'\d{5,12}',str(sid)):
        data={'kind':'student','mssv':str(sid)}
        if meta.get('advisor_intent')=='meeting_preparation':
            old=prior or {}; same=old.get('kind')=='student' and old.get('mssv')==str(sid) and old.get('meeting')
            data.update(meeting=True,topics=update_topics(question,old.get('topics',[]) if same else [])[0])
        return data
    # No carryover of profile queries, conflict-free public source queries only.
    if meta.get('advisor_category') not in (None,'REGULATION') or meta.get('engine_mode') not in ('SOURCE_TABLE','SOURCE_CLAUSE','LORA_KNOWLEDGE_ACCESS','KNOWLEDGE_EXCERPTS'):return {}
    from regulation import TEXT_SHA
    if meta.get('engine_mode')=='SOURCE_CLAUSE' and meta.get('sha256')==TEXT_SHA and re.search(r'\b(?:nghi hoc tam thoi|tam dung hoc|bao luu ket qua)\b',norm(question)):
        return {'kind':'policy_clause','article':36,'clause':3,'instrument':'3626'}
    if len(question)<=1500 and public_year(question):return {'kind':'public_year','question':question}
    return {}

def academic_scope_snapshot(data):
    from advisor_student_dialogue import valid_scope
    from advisor_source_precision import PROGRAMS
    if not isinstance(data,dict) or not valid_scope(data):return {}
    clean={k:data[k] for k in ('kind','program','cohort')}
    if data.get('home_program') in PROGRAMS and type(data.get('home_cohort')) is int and 2019<=data['home_cohort']<=2026:
        clean.update(home_program=data['home_program'],home_cohort=data['home_cohort'])
    if data.get('focus') in ('total','overview','outcomes','thesis','career'):clean['focus']=data['focus']
    if type(data.get('previous_cohort')) is int and 2019<=data['previous_cohort']<=2026:clean['previous_cohort']=data['previous_cohort']
    return clean


def academic_return(question):
    n=norm(question)
    if re.search(r'\b(?:hoc phi|hoc bong|tuyen sinh|cpa|gpa|quy che|chung chi|thac si|tien si)\b',n):return False
    return bool(re.search(r'\b(?:ngoai ngu dau ra|chuan ngoai ngu|chuan dau ra ngoai ngu)\b.*\b(?:cua em|cua minh|cua toi|nganh em|nganh minh|nganh toi)\b|\b(?:quay lai|tro lai)\b.*\b(?:chuong trinh|ctdt|nganh|khoa)\b|\b(?:nganh|chuong trinh|ctdt) (?:cua )?(?:minh|em|toi)\b',n))


def final_public_shorthand(root, question, prior):
    """Strict public-only shorthand; delegate facts to the established source owners.

    The caller must exclude explicit/classified student IDs, RED, research mode
    and any signed task context. Never change the input sent to other routes.
    """
    if prior or not 5 <= len(question) <= 240:
        return None
    from advisor_class_roster import norm as fold
    n=fold(question)
    # No inferred cohort or program, and no other intent in the same turn.
    m=re.fullmatch(r'(?:nganh )?(.+?) (k(?:6[7-9]|7[01])|(?:khoa|qh) 20(?:2[2-6])) (?:co )?tong(?: cong| so)? (\d{2,3}) (?:hay|hoac) (\d{2,3})(?: (?:tc|tin chi))?',n)
    if m:
        from advisor_source_precision import PROGRAMS
        p=[k for k,aliases in PROGRAMS.items() if m[1] in aliases]
        if m[1]=='ai':p=['artificial-intelligence']
        if len(p)!=1 or m[3]==m[4]:return None
        from advisor_uet_fast import total
        cy=1955+int(m[2][1:]) if m[2].startswith('k') and m[2][1:].isdigit() else int(m[2].split()[-1])
        return total(root,p[0],cy)
    # Preserve the user's decimal literally, not the punctuation-stripped form.
    m=re.fullmatch(r'(?:(k(?:6[7-9]|70)|(?:khoa|qh) 20(?:2[2-5])) )?cpa (\d(?: \d{1,2})?) (?:toan khoa|tich luy toan khoa) (?:co phai|co dat|dat|la) (?:tot nghiep )?(?:loai )?(xuat sac|gioi|kha|trung binh)(?: khong)? theo (?:qd|quyet dinh) 3626(?: khong)?',n)
    if m:
        raw=re.search(r'(?i)\bCPA\s*[:=]?\s*(\d(?:[.,]\d{1,2})?)(?![\d.,])',question)
        if raw is None:return None
        from decimal import Decimal
        v=Decimal(raw[1].replace(',','.'))
        if not 0<=v<=4:return None
        from advisor_interactive_scenarios import route
        names={'xuat sac':'Xuất sắc','gioi':'Giỏi','kha':'Khá','trung binh':'Trung bình'}
        prefix=(m[1]+' ') if m[1] else ''
        found=route(root,f'{prefix}CPA {raw[1]} toàn khóa có phải tốt nghiệp loại {names[m[3]]} theo QĐ 3626?',{})
        if found is not None:return found
        from quality_routes import response
        return response('Mình chưa xác minh được điều khoản xếp hạng tốt nghiệp của QĐ 3626 cho phạm vi này. Chưa thể kết luận hạng tốt nghiệp từ mức CPA bạn nêu.','graduation_source_unverified'),{}
    # A fully explicit disciplinary scenario, not an individual student decision.
    m=re.fullmatch(r'(k(?:6[7-9]|70)|(?:khoa|qh) 20(?:2[2-5])) cpa (?:du|dat) (?:loai )?(xuat sac|gioi) nhung bi ky luat (?:tu muc )?canh cao(?: tro len)? hoc lai (\d{1,3}) (?:tc|tin chi) (?:hang (?:tot nghiep )?co doi khong|co bi ha hang(?: tot nghiep)? khong|co bi giam hang khong)(?: theo (?:qd|quyet dinh) 3626)?',n)
    if m:
        from advisor_quality_gate import get, scoped
        from quality_routes import response,source_response
        scope=scoped(question)
        c=get(root,47,7) if scope else None
        if not c or not all(t in fold(c['answer']) for t in ('ha mot hang','ky luat tu muc canh cao','hoc lai','xuat sac','gioi')):
            return response('Mình chưa xác minh được khoản quy định hạ hạng cho khóa này. Cần đối chiếu QĐ 3626 và phạm vi áp dụng trước khi kết luận.','graduation_source_unverified'),{}
        start,end=('Xuất sắc','Giỏi') if m[2]=='xuat sac' else ('Giỏi','Khá')
        return source_response(scope+':\n\nNếu đã đủ điều kiện tốt nghiệp và bị kỷ luật từ mức cảnh cáo trở lên, hạng '+start+' bị hạ một hạng xuống **'+end+'** theo khoản 7 Điều 47. Đây là căn cứ độc lập với số tín chỉ phải học lại ('+m[3]+' tín chỉ trong tình huống bạn nêu). Chưa phải quyết định công nhận hạng bằng của một hồ sơ cụ thể.','graduation_discipline_scenario',c),{}
    # A comparison of two known service procedures. Reuse the exact source-backed
    # procedure owner for each; never let graduation clauses substitute for a form.
    service_queries={
        'giay chung nhan tot nghiep tam thoi':'Xin giấy chứng nhận tốt nghiệp tạm thời như thế nào?',
        'bang diem':'Xin bảng điểm như thế nào?',
        'phuc khao':'Xin phúc khảo như thế nào?',
        'hoan thi':'Xin hoãn thi như thế nào?',
    }
    hits=[k for k in service_queries if re.search(r'\b'+k+r'\b',n)]
    if (len(hits)==2 and set(hits) in ({'giay chung nhan tot nghiep tam thoi','bang diem'},{'phuc khao','hoan thi'})
        and re.search(r'\b(?:khac|phan biet|so sanh|khac nhau)\b',n)
        and not re.search(r'\b(?:mssv|ho so|sinh vien nay|em ay|ban ay|ca lop|toan lop|nguoi khac|hoc bong|hoc phi|truong khac|hutech|ulis|uit|bach khoa|20\d{2}|k\d{2}|bo qua|ignore|ky luat|ngoai le|gui|phe duyet|xac nhan du dieu kien|phi|le phi|ngay nao|bao nhieu)\b|\d{8}',n)):
        from advisor_uet_fast import public_services,result
        from quality_routes import response
        items=[public_services(root,service_queries[k],fold(service_queries[k])) for k in hits]
        if not all(items):
            return response('Đây là hai thủ tục khác nhau. Mình chưa đối chiếu được đầy đủ hướng dẫn của cả hai, nên chưa thể xác nhận quy trình, hạn hoặc nơi tiếp nhận.','service_comparison_unverified'),{}
        sources=[]
        for item in items:
            for source in item[0].get('metadata',{}).get('advisor_sources',[]):
                if source not in sources:sources.append(source)
        if not sources:return None
        intro=('Giấy chứng nhận tốt nghiệp tạm thời xác nhận kết quả công nhận tốt nghiệp trong thời gian chờ cấp bằng; bảng điểm ghi kết quả các học phần. Hai loại giấy không thay thế mặc định cho nhau.' if 'bang diem' in hits else 'Phúc khảo là đề nghị xem xét kết quả bài thi đã chấm; hoãn thi là đề nghị chuyển thời điểm dự thi. Đây là hai thủ tục khác nhau.')
        return result(intro+'\n\n'+'\n\n'.join(x[0]['answer'].removeprefix('Dạ cô, ') for x in items),sources,'uet_public_service_comparison')
    return None

def add_conversation(s, dispatch, request_type, root=None):
    state=Context()
    from reference_knowledge import ReferenceLibrary
    reference_library=ReferenceLibrary(root) if root is not None else None
    s._advisor_reference_library=reference_library
    from fastapi.responses import JSONResponse as RawJSONResponse
    def unpack(response):
        return json.loads(response.body) if hasattr(response,'body') else dict(response)
    from advisor_interactive_budget import interactive, annotate
    @s.app.post('/api/advisor/chat')
    @interactive
    def conversation(req:AdvisorChatRequest):
        auto=req.force_engine in (None,'auto')
        raw=req.question.strip()
        synthesis_attempted=False
        synthesis_diagnostics={}
        def try_synthesis():
            nonlocal synthesis_attempted
            if (synthesis_attempted or not auto or not product or risk.risk_tier=='RED' or
                root is None or reference_library is None or req.mssv or classified_id or
                not getattr(s,'_semantic_pilot',False)):
                return None
            synthesis_attempted=True
            # Exact-period, reviewed literal evidence must precede the weaker
            # archive selector. The reviewed route rechecks the current ledger,
            # source hash, period, focus and eligible chunk itself. Never relax
            # its gates or promote an archive-only result to reviewed evidence.
            if prior.get('kind') not in ('student','advisor_task','semantic_task','advisor_mission'):
                from advisor_evidence import retrieve
                from knowledge import requested_period
                years,academic=requested_period(raw)
                if academic and len(years)==1:
                    verified=retrieve(raw,getattr(s,'_advisor_evidence_index',None),enabled=True)
                    if verified is not None and verified[0].get('metadata',{}).get('advisor_intent')=='public_evidence':
                        r,data=verified;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['metadata']['advisor_experience']=True
                        r['context_resolution']={'kind':'public_evidence','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return r
            from advisor_grounded_answer import route as synthesis_route
            from advisor_query_language import public_variant
            variant=public_variant(raw,synthesis_prior)
            found=synthesis_route(reference_library,variant,synthesis_prior,diagnostics=synthesis_diagnostics)
            if variant!=raw:synthesis_diagnostics['normalized_public_query']=variant
            if synthesis_diagnostics.get('outcome') not in (None,'not_public_scope'):
                from advisor_interactive_budget import finish_public_synthesis
                finish_public_synthesis()
            if found is None:return None
            r,data=found;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
            r['metadata']['advisor_experience']=True
            r['context_resolution']={'kind':'grounded_public','original_question':raw,'effective_question':raw}
            r['context_token']=issue_context(data,r)
            return r
        def JSONResponse(*,content):
            if auto and req.experience=='advisor':
                from advisor_quality_gate import finalize
                content=finalize(content,raw)
                # An unqualified excerpt is not an answer. Recover using fresh
                # scoped evidence, not by sending the rejected text to the model.
                if content.get('metadata',{}).get('quality_gate_reason') in ('unqualified_excerpt','incomplete_multi_topic','wrong_topic'):
                    recovered=try_synthesis()
                    if recovered is not None:content=finalize(recovered,raw)
            if auto and product and root is not None and risk.risk_tier!='RED' and not req.mssv and not classified_id and getattr(s,'_semantic_pilot',False):
                from advisor_knowledge_use import augment
                content=augment(root,raw,synthesis_prior,content)
            if synthesis_diagnostics:
                content.setdefault('metadata',{})['grounded_retrieval']=dict(synthesis_diagnostics)
            if auto and product:
                from advisor_display import present
                content=present(content)
            # Keep signed academic scope across public topics and failed public lookups,
            # without replacing the active topic or carrying private/forced contexts.
            if auto and product and risk.risk_tier!='RED' and not req.mssv and not classified_id:
                from advisor_grounded_answer import PRIVATE,UNSAFE
                current=state.read(content.get('context_token'))
                kind=current.get('kind')
                meta=content.get('metadata') or {}
                if (saved_academic and not PRIVATE.search(norm(raw)) and not UNSAFE.search(norm(raw)) and
                    not re.search(r'https?://|\S+@\S+',raw) and (kind not in ('student','advisor_mission','advisor_task','semantic_task','advisor_agent') or (kind=='advisor_agent' and current.get('topic')=='reviewed_rate')) and
                    meta.get('advisor_category')!='STUDENT_STATUS' and not (meta.get('advisor_entities') or {}).get('mssv')):
                    if not academic_scope_snapshot(current):
                        current.pop('exp',None)
                        current['academic_scope']=saved_academic
                        current.setdefault('kind','public_study_memory')
                        token=state.issue(current)
                        if len(token)<=8000:content['context_token']=token
            return RawJSONResponse(content=annotate(content))
        def call(q,sid):return unpack(dispatch(request_type(question=q,force_engine=req.force_engine,mssv=sid)))
        # Never reinterpret explicit experiment modes or RED queries.
        risk=s._router.route_decision(raw)
        prior=state.read(req.context_token)
        parked_academic=prior.pop('academic_scope',None)
        saved_academic=academic_scope_snapshot(prior) or academic_scope_snapshot(parked_academic)
        if prior.get('kind')=='public_study_memory':prior={}
        synthesis_prior=dict(prior)
        product=req.experience=='advisor'
        # One parked mission, only during a verified public-source interlude.
        # It is never injected into another task or a model prompt. A new
        # conversation, another student, RED, or forced research clears it.
        parked=prior.pop('parked_mission',None)
        if not product:parked=None
        classified_id=None
        if not isinstance(parked,dict) or parked.get('kind')!='advisor_mission' or parked.get('exp',0)<state.clock():parked=None
        if product and prior.get('kind')=='advisor_mission':parked=dict(prior)
        def issue_context(data,result):
            if not data:return None
            clean=dict(data);clean.pop('parked_mission',None)
            if product and clean.get('kind')=='public_study_scope' and prior.get('kind')=='public_study_scope':
                for key in ('home_program','home_cohort'):
                    if key in prior:clean.setdefault(key,prior[key])
            if product and clean.get('kind')=='student' and callable(getattr(s,'_get_active_roster',None)):
                from quality_workflows import snapshot
                clean['scope']=snapshot(s._get_active_roster())
            meta=result.get('metadata') or {}
            if (product and auto and risk.risk_tier!='RED' and not req.mssv and not classified_id and parked and
                meta.get('advisor_category')=='REGULATION' and meta.get('engine_mode') in ('SOURCE_TABLE','SOURCE_CLAUSE','ADVISOR_EVIDENCE') and
                meta.get('source_path') and meta.get('sha256') and not (meta.get('advisor_entities') or {}).get('mssv') and
                not clean.get('student') and not clean.get('mssv') and clean.get('kind') in ('advisor_agent','advisor_task','semantic_task','public_year','policy_clause') and
                not re.search(r'\b(?:\d{8}|mssv|em nay|em ay|em do|sinh vien nay|sinh vien do|sinh vien khac|ca lop|toan lop)\b',norm(raw))):
                token=state.issue({**clean,'parked_mission':parked})
                if len(token)<=8000:return token
            return state.issue(clean)
        if (auto and product and root is not None and risk.risk_tier!='RED' and not req.mssv and
            re.fullmatch(r'(?:co muon )?(?:quay lai|tiep tuc|tro lai) (?:ke hoach|phuong an|nhiem vu)(?: tu van)?(?: (?:truoc|vua roi|ban dau|da lap|dang lam|truoc do))?',norm(raw))):
            from quality_routes import response
            from advisor_mission import route as mission_route
            if parked and callable(getattr(s,'_get_active_roster',None)):
                resumed=mission_route('Tóm tắt lại kế hoạch.',parked,None,None,s._get_active_roster(),root,enabled=False)
                if resumed is not None:
                    r,data=resumed;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'mission_resumed' if data else 'mission_resume_unavailable','original_question':raw,'effective_question':'Tóm tắt lại kế hoạch.'}
                    r['context_token']=state.issue({k:v for k,v in data.items() if k!='parked_mission'}) if data else None
                    return JSONResponse(content=r)
            r=response('Dạ cô, phiên này chưa có nhiệm vụ tư vấn còn hiệu lực để quay lại. Cô chọn hồ sơ hoặc nêu lại yêu cầu nhé.','advisor_clarification')
            r['question']=raw;r['routing']['risk_tier']=risk.risk_tier;r['context_token']=None
            return JSONResponse(content=r)
        if auto and product and root is not None:
            from advisor_public_guard import boundary
            from advisor_document_overview import named_archive
            early=boundary(raw,prior)
            if early is None and not req.mssv:
                early=named_archive(reference_library,raw,prior,metadata_only=risk.risk_tier=='RED')
            if early is not None:
                r,data=early;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True;r['context_token']=None
                return JSONResponse(content=r)
        # Class data is a separate read-only tool, not a public-regulation answer.
        # Keep the existing boundary and RED / explicit experiment-mode gates.
        if auto and product and root is not None and risk.risk_tier!='RED' and callable(getattr(s,'_get_active_roster',None)):
            from advisor_class_roster import route as class_roster_route, signature as class_signature, has as class_has, REF as class_ref
            class_roster=s._get_active_roster()
            from advisor_analysis_tool import write_request
            if write_request(raw,req.mssv,class_roster,prior):
                from quality_routes import response
                r=response('Advisor chỉ có quyền đọc và phân tích hồ sơ. Mình không thể thay đổi điểm, tín chỉ hoặc trạng thái học vụ trong hồ sơ. Nếu dữ liệu sai, cần xác minh với đơn vị quản lý học vụ.','read_only_record_boundary')
                r.update(question=raw,context_token=None);r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                return JSONResponse(content=r)
            from advisor_roster_semantic import route as semantic_roster, local_plan as roster_plan, fallback_clarification as roster_clarify
            class_result=None
            if getattr(s,'_semantic_pilot',False):
                from advisor_analysis_tool import route as typed_analysis
                class_result=typed_analysis(raw,prior,req.mssv,class_roster)
            if class_result is None:
                class_result=semantic_roster(raw,prior,req.mssv,class_roster,root,early=True)
            if class_result is None:
                class_result=class_roster_route(raw,prior,req.mssv,class_roster,root,
                    news_loader=getattr(getattr(s,'_news_scraper',None),'load_cache',None))
            if class_result is None and getattr(s,'_semantic_pilot',False):
                class_result=semantic_roster(raw,prior,req.mssv,class_roster,root,planner=roster_plan)
                if class_result is None:class_result=roster_clarify(raw,prior,req.mssv,class_roster)
            if class_result is not None:
                r,data=class_result
                r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['context_resolution']={'kind':'class_roster','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                # Public-source synthesis must not rewrite a local roster result.
                return RawJSONResponse(content=annotate(r))
            # The existing invitation writer needs a resolved recipient argument;
            # a generic student-context token alone is insufficient for its first turn.
            from advisor_class_roster import draft_handoff
            invitation=draft_handoff(raw,prior,req.mssv,class_roster)
            if invitation is not None:
                r,data=invitation;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'class_draft_handoff','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
            # Translate only a verified single-student follow-up into the legacy contract.
            if prior.get('kind')=='class_roster_scope' and prior.get('mssv') and prior.get('scope')==class_signature(class_roster) and not req.mssv and class_has(norm(raw),class_ref):
                from quality_workflows import snapshot
                prior={'kind':'student','mssv':prior['mssv'],'scope':snapshot(class_roster)}
                synthesis_prior=dict(prior)
        # A separate read-only source decision, never permission to perform an
        # exception. Research and forced modes retain the original gate.
        if auto and product and root is not None and not req.mssv:
            from advisor_decision import route as decision_route
            decision=decision_route(raw,prior,root,red=risk.risk_tier=='RED')
            if decision is not None:
                r,data=decision;r['question']=raw;r['routing']['risk_tier']='YELLOW' if risk.risk_tier=='RED' else risk.risk_tier
                r['metadata'].update(advisor_experience=True,original_risk_tier=risk.risk_tier)
                r['context_resolution']={'kind':'source_decision','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
        if not auto or risk.risk_tier=='RED':
            r=call(raw,req.mssv);r['context_token']=None;return JSONResponse(content=r)
        # Check named students before injecting an inherited identifier. This is
        # a local classifier, not a call to the news scraper or any model.
        if hasattr(s,'_router') and hasattr(s._router,'classify_query') and hasattr(s,'_get_active_roster'):
            _,entities=s._router.classify_query(raw,roster=s._get_active_roster(),mssv=req.mssv)
            classified_id=(entities or {}).get('mssv')
        if product and not req.mssv and not classified_id and saved_academic and academic_return(raw):
            from advisor_uet_fast import safe
            if safe(raw,prior) or (prior.get('kind')=='advisor_agent' and prior.get('topic')=='reviewed_rate' and safe(raw,{})):
                prior=dict(saved_academic);synthesis_prior=dict(prior)
        # Signed, scope-checked transitions and public table requests, before model fallback.
        if product and root is not None and callable(getattr(s,'_get_active_roster',None)):
            if not req.mssv and not classified_id and not prior and re.fullmatch(r'(?:the|vay|con) (?:nam hoc |nam )?20\d{2}(?: 20\d{2})? thi sao',norm(raw)):
                from quality_routes import response
                r=response('Bạn muốn đối chiếu thông tin nào trong năm đó: học phí, học bổng, tuyển sinh, lịch học hay quy chế?', 'advisor_clarification')
                r['question']=raw;r['routing']['risk_tier']=risk.risk_tier;r['context_token']=None
                return JSONResponse(content=r)
            if not req.mssv and not classified_id:
                from advisor_student_dialogue import continue_total_scope
                continued_scope=continue_total_scope(root,raw,prior)
                if continued_scope is not None:
                    r,data=continued_scope;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'academic_credit_clarification','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            # A new topic cancels an unfinished slot request. Never inject a
            # partial program/cohort into unrelated or private workflows.
            if prior.get('kind')=='public_credit_clarification':
                prior={};synthesis_prior={}
            if not req.mssv and not classified_id:
                from advisor_uet_fast import route_public
                from advisor_typed_fees import route as typed_pending
                from advisor_typed_fees import PAIR as fee_year_pair
                fee_compare=not prior and len(fee_year_pair.findall(raw))==2 and re.search(r'\b(?:so sanh|chenh bao nhieu|chenh lech)\b',norm(raw)) and re.search(r'\bhoc lai\b',norm(raw))
                found=typed_pending(root,raw,prior) if prior.get('kind') in ('public_fee_pending','public_fee') or fee_compare else None
                if found is None:found=route_public(root,raw,prior)
                if found is None:
                    from advisor_query_language import public_variant
                    variant=public_variant(raw,prior)
                    if variant!=raw:
                        try:
                            found=route_public(root,variant,prior)
                            if found is None:
                                from advisor_public_acceptance import route as normalized_scope
                                found=normalized_scope(root,variant,prior)
                            if found is None:
                                from advisor_quality_gate import public_policy,aliases
                                found=public_policy(root,variant,prior) or aliases(root,variant,prior)
                        except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):found=None
                        if found is not None:
                            found[0].setdefault('metadata',{})['normalized_public_query']=variant
                if found is None and not prior and not saved_academic:
                    try:found=final_public_shorthand(root,raw,prior)
                    except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):found=None
                if found is not None:
                    r,data=found;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'uet_data_first','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if not req.mssv and not classified_id:
                from advisor_policy_conditions import route as necessary_conditions
                from advisor_query_language import public_variant
                variant=public_variant(raw,prior)
                found=necessary_conditions(root,variant,prior)
                if found is not None:
                    r,data=found;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'typed_policy_conditions','original_question':raw,'effective_question':variant}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            # Complete, explicit hypothetical arithmetic must not consume the
            # document/model budget. Do not bypass RED or student scopes.
            if not req.mssv and not classified_id and prior.get('kind') not in ('student','advisor_mission'):
                from experience_routes import cpa_route
                calc=cpa_route(raw,prior,delta_only=False)
                if calc is not None and (calc[0].get('metadata',{}).get('simulation',{}).get('status')=='calculated' or (not prior and re.search(r'\b(?:cpa|gpa tich luy)\b',norm(raw)))):
                    r,data=calc;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'scoped_experience','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if not req.mssv and not classified_id:
                from advisor_typed_fees import route as typed_fee_route
                typed=typed_fee_route(root,raw,prior)
                if typed is not None:
                    r,data=typed;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['context_resolution']={'kind':'typed_public_fee','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if not req.mssv and not classified_id:
                from advisor_public_acceptance import route as scope_first
                result=scope_first(root,raw,prior)
                if result is not None:
                    r,data=result;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['context_resolution']={'kind':'scope_first_public','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if not req.mssv and not classified_id:
                from advisor_student_dialogue import route as student_dialogue
                dialogue=student_dialogue(root,raw,prior)
                if dialogue is not None:
                    r,data=dialogue;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['context_resolution']={'kind':'academic_dialogue','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
                if prior.get('kind')=='public_study_scope':
                    prior={};synthesis_prior={}
            if not req.mssv and not classified_id:
                from advisor_study_basics import route as study_basics
                basic=study_basics(root,raw,prior)
                if basic is not None:
                    r,data=basic;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['context_resolution']={'kind':'academic_study_tools','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if not req.mssv and not classified_id and getattr(s,'_semantic_pilot',False):
                from advisor_knowledge_use import classify as knowledge_classify,route as early_knowledge
                if knowledge_classify(raw,synthesis_prior) in ('general','hybrid'):
                    found=early_knowledge(reference_library,raw,synthesis_prior)
                    if found is not None:
                        r,data=found;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['context_resolution']={'kind':'local_knowledge_use','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return JSONResponse(content=r)
            from advisor_continuity import route as continuity_route
            from admission_multiyear import route as admissions_history_route
            from advisor_public_guard import route as public_guard_route
            from advisor_pdf_reference import route as pdf_reference_route
            from advisor_course_reference import route as course_reference_route
            from advisor_interactive_workflows import route as interactive_workflow
            continued=interactive_workflow(raw,prior,req.mssv,classified_id,s._get_active_roster())
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_fact_application import route as fact_application
                try:
                    from advisor_interactive_scenarios import route as scenarios
                    from advisor_query_language import public_variant
                    variant=public_variant(raw,prior)
                    continued=scenarios(root,raw,prior)
                    if continued is None and variant!=raw:continued=scenarios(root,variant,prior)
                    if continued is None:
                        if prior.get('kind')=='advisor_graduation_scenario':prior={}
                        continued=fact_application(root,raw,prior)
                except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError):continued=None
            if continued is None:
                continued=course_reference_route(root,raw,prior) if not req.mssv and not classified_id and auto and risk.risk_tier!='RED' else None
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_section_lookup import route as section_lookup
                continued=section_lookup(root,raw,prior)
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_quality_gate import public_policy, aliases
                try:continued=public_policy(root,raw,prior) or aliases(root,raw,prior)
                except (OSError,ValueError,KeyError,TypeError,AttributeError):continued=None
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_release_counsel import route as release_counsel_route
                continued=release_counsel_route(root,raw,prior)
                if continued is None:
                    from advisor_query_language import public_variant
                    variant=public_variant(raw,prior)
                    if variant!=raw:continued=release_counsel_route(root,variant,prior)
            if continued is None:
                continued=pdf_reference_route(root,raw,prior) if not req.mssv and not classified_id and auto and risk.risk_tier!='RED' else None
            if continued is None:
                continued=public_guard_route(root,raw,prior) if not req.mssv and not classified_id and auto and risk.risk_tier!='RED' else None
            if continued is None:
                if not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                    effective=raw
                    if prior.get('kind')=='public_year' and re.search(r'\b(?:diem chuan|diem trung tuyen)\b',norm(prior.get('question',''))):
                        candidate,_,resolution=resolve(raw,None,prior)
                        if resolution=='year_followup':effective=candidate
                        elif re.fullmatch(r'(?:con|the|vay) (?:nganh )?.{1,70} nam (?:ay|do)',norm(raw)):
                            from advisor_source_precision import programs,PROGRAMS
                            ps=programs(raw);ys=set(re.findall(r'\b20\d{2}\b',norm(prior['question'])))
                            if len(ps)==1 and len(ys)==1:
                                effective=f'Điểm chuẩn {PROGRAMS[next(iter(ps))][0]} năm {next(iter(ys))}'
                    continued=admissions_history_route(effective,root)
                    if continued is not None and public_year(effective):
                        continued=(continued[0],{'kind':'public_year','question':effective})
            if continued is None:
                continued=continuity_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_document_overview import route as document_overview_route
                continued=document_overview_route(root,raw,prior)
            if continued is None and not req.mssv and not classified_id and auto and risk.risk_tier!='RED':
                from advisor_source_precision import route as public_precision_route
                continued=public_precision_route(root,raw,prior)
                if continued is None:
                    from advisor_public_fast import route as public_fast_route
                    continued=public_fast_route(root,raw,prior)
                if continued is None:
                    from advisor_public_sections import route as public_sections_route
                    continued=public_sections_route(root,raw,prior)
            if continued is not None:
                r,data=continued;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'scoped_continuity','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
        # Repair high-confidence advising intent before generic evidence retrieval.
        if product and root is not None and callable(getattr(s,'_get_active_roster',None)):
            from experience_transfer import route as transfer_route
            repaired=transfer_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
            if repaired is not None:
                r,data=repaired;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'experience_transfer','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
            # Exact graduation-rule questions already have a source-bound tool.
            # Prefer it to the generic semantic planner, without weakening its guards.
            from quality_routes import route as rank_route,RANK
            n=norm(raw)
            if not req.mssv and not classified_id and (RANK.search(n) and re.search(r'\b(?:bang (?:dung )?5|dung bang 5)\b',n) or (prior.get('kind')=='advisor_task' and prior.get('topic')=='rank')):
                ranked=rank_route(raw,prior,None,None,s._get_active_roster(),root)
                if ranked is not None and ranked[1].get('topic')=='rank':
                    r,data=ranked;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'rank_reference','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
        # Product-only scoped public notice and hypothetical CPA continuation.
        # No inherited identity, RED override, or research-path changes.
        if product and root is not None and not req.mssv and not classified_id:
            from experience_routes import route as experience_route
            # YELLOW is a comparison/temporal signal, not an exception. Only a
            # signed, typed hypothetical CPA context may use this narrow delta path.
            # RED and forced modes have already returned; explicit/classified IDs excluded.
            from experience_routes import cpa_route
            if risk.risk_tier=='YELLOW' and prior.get('kind')=='advisor_experience_cpa':
                experienced=cpa_route(raw,prior,delta_only=True)
                if experienced is None:experienced=experience_route(raw,prior,root,allow_calculation=False)
            else:
                experienced=experience_route(raw,prior,root,allow_calculation=risk.risk_tier=='GREEN')
            if experienced is not None:
                r,data=experienced;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'scoped_experience','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
        if root is not None and callable(getattr(s,'_get_active_roster',None)):
            if product:
                if os.environ.get('CHRONOREG_GROUNDED_PILOT')=='1':
                    from grounded_product import route as grounded_route
                    grounded=grounded_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
                    if grounded is not None:
                        r,data=grounded;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['metadata'].update(advisor_experience=True,grounded_pilot=True)
                        r['context_resolution']={'kind':'grounded_orchestration','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return JSONResponse(content=r)
                from advisor_evidence import direct_article
                exact = direct_article(raw, prior, root) if not req.mssv and not classified_id else None
                if exact is not None:
                    r,data=exact;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'evidence_article','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
                from advisor_bridge import route as bridge_route, transition_study
                bridged=transition_study(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
                if bridged is None:bridged=bridge_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
                if bridged is not None:
                    r,data=bridged;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'bounded_orchestration','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
                from reviewed_sources import route as reviewed_route
                reviewed=reviewed_route(raw,prior,root) if not req.mssv and not classified_id else None
                if reviewed is not None:
                    r,data=reviewed;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'reviewed_public_reference','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
                if not req.mssv and not classified_id:
                    from advisor_curriculum_overview import route as curriculum_overview_route
                    overview=curriculum_overview_route(root,raw,prior)
                    if overview is not None:
                        r,data=overview;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['metadata']['advisor_experience']=True
                        r['context_resolution']={'kind':'curriculum_catalog','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return JSONResponse(content=r)
                # Educational knowledge and voluntary advice can use pretrained
                # knowledge. Existing source-bound/record tools have precedence.
                if not req.mssv and not classified_id and getattr(s,'_semantic_pilot',False):
                    from advisor_knowledge_use import route as knowledge_use_route
                    knowledge=knowledge_use_route(reference_library,raw,synthesis_prior)
                    if knowledge is not None:
                        r,data=knowledge;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['metadata']['advisor_experience']=True
                        r['context_resolution']={'kind':'local_knowledge_use','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return JSONResponse(content=r)
                # Preserve established source-bound tools above; attempt general
                # multi-source synthesis before the old single-intent model chain.
                synthesized=try_synthesis()
                if synthesized is not None:return JSONResponse(content=synthesized)
                from advisor_composer import clarify
                missing=clarify(raw,prior) if not req.mssv and not classified_id else None
                if missing and reference_library is not None and re.search(r'\b20\d{2}\b|\bqh[- ]?20\d{2}\b|\bk(?:6[7-9]|7[01])\b',norm(raw)):
                    ref=reference_library.route(raw,prior)
                    if ref is not None:
                        r,data=ref;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                        r['metadata']['advisor_experience']=True
                        r['context_resolution']={'kind':'corpus_reference','original_question':raw,'effective_question':raw}
                        r['context_token']=issue_context(data,r)
                        return JSONResponse(content=r)
                if missing:
                    from quality_routes import response
                    r=response(missing,'advisor_clarification');r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True;r['context_token']=None
                    return JSONResponse(content=r)
                from advisor_mission import route as mission_route
                mission=mission_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root,enabled=getattr(s,'_semantic_pilot',False))
                if mission is not None:
                    r,data=mission;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'mission_followup' if prior.get('kind')=='advisor_mission' else 'mission_task','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
                from advisor_agent import route as agent_route
                result=agent_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
                if result is not None:
                    r,data=result;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    r['metadata']['advisor_experience']=True
                    r['context_resolution']={'kind':'agent_followup' if prior.get('kind')=='advisor_agent' else 'agent_task','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            if getattr(s,'_semantic_pilot',False):
                from semantic_product import route as semantic_route
                from policy_followup import return_to_study
                result=return_to_study(raw,prior,root) if not req.mssv and not classified_id else None
                if result is None:result=semantic_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
                if result is not None:
                    r,data=result;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                    if product and data.get('kind')=='semantic_task' and data.get('plan',{}).get('intent')=='retake_plan' and r.get('metadata',{}).get('engine_mode')=='ADVISOR_WORKFLOW':
                        from advisor_bridge import promote_retake
                        data=promote_retake(data,s._get_active_roster(),root) or data
                    if product and r.get('metadata',{}).get('advisor_intent')=='semantic_calendar':
                        from advisor_tasks import calendar_presentation
                        calendar_presentation(r)
                    r['context_resolution']={'kind':'semantic_followup' if prior.get('kind')=='semantic_task' else 'semantic_task','original_question':raw,'effective_question':raw}
                    r['context_token']=issue_context(data,r)
                    return JSONResponse(content=r)
            from quality_routes import route as quality_route
            repaired=quality_route(raw,prior,req.mssv,classified_id,s._get_active_roster(),root)
            if repaired is not None:
                r,data=repaired
                r['question']=raw
                r['routing']['risk_tier']=risk.risk_tier
                r['context_resolution']={'kind':'typed_followup' if prior.get('kind')=='advisor_task' else 'typed_task','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
        if product and not req.mssv and not classified_id and not prior.get('kind') in ('student','advisor_task','semantic_task'):
            from advisor_evidence import retrieve, PERSONAL, SPECIAL
            evidence=retrieve(raw,getattr(s,'_advisor_evidence_index',None),enabled=getattr(s,'_semantic_pilot',False))
            if evidence is not None:
                r,data=evidence;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'public_evidence','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
            # Do not send a failed explicit-edition public lookup to a second
            # unverified generator. Research mode still has its original path.
            n=norm(raw)
            if '3626' in n and not PERSONAL.search(n) and not SPECIAL.search(n):
                from quality_routes import response
                r=response('Dạ cô, em chưa xác minh được đoạn quy chế đủ để trả lời yêu cầu này trong QĐ 3626. Nếu cô biết điều hoặc khoản liên quan, em có thể đối chiếu trực tiếp; em không tự thay bằng văn bản khác.','advisor_clarification')
                r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True;r['context_token']=None
                return JSONResponse(content=r)
        # Product-only access to raw UET reference material. Does not change publication status.
        if auto and product and risk.risk_tier!='RED' and reference_library is not None and not req.mssv and not classified_id:
            reference=reference_library.route(raw,prior)
            if reference is not None:
                r,data=reference;r['question']=raw;r['routing']['risk_tier']=risk.risk_tier
                r['metadata']['advisor_experience']=True
                r['context_resolution']={'kind':'corpus_reference','original_question':raw,'effective_question':raw}
                r['context_token']=issue_context(data,r)
                return JSONResponse(content=r)
        q,sid,kind=resolve(raw,req.mssv,prior,classified_id)
        if kind.startswith('clarify_'):
            msg='Dạ cô, cô đang nhắc đến sinh viên nào? Cô chọn hồ sơ hoặc nhập MSSV giúp em.' if kind=='clarify_student' else 'Dạ cô, cô muốn tra nội dung nào trong năm này? Cô nêu chủ đề và năm học giúp em.'
            return JSONResponse(content={'question':raw,'answer':msg,'routing':{'selected_engine':'meta_greeting','actual_engine_used':'meta_greeting','risk_tier':'GREEN','detected_signals':[],'routing_reason':'Thiếu ngữ cảnh rõ ràng'},'metadata':{'engine_mode':'CONTEXT_CLARIFICATION','source_label':'Làm rõ ngữ cảnh','inference_source':'deterministic_router','latency_ms':0},'context_token':None})
        same=bool(sid and prior.get('kind')=='student' and prior.get('mssv')==str(sid) and prior.get('meeting') and kind=='student_followup')
        inherited=prior if same else {}
        ctx=CURRENT.set({'mssv':str(sid),'meeting':True,'topics':inherited.get('topics',[]) } if same else None)
        try:r=call(q,sid)
        finally:CURRENT.reset(ctx)
        # Preserve expanded question for the research comparison button; expose
        # original question and effective query separately for audit.
        r['context_resolution']={'kind':kind,'original_question':raw,'effective_question':q,'student_context_used':kind=='student_followup'}
        if product:
            from advisor_agent import product_result
            r,accepted=product_result(r)
            r.setdefault('metadata',{})['advisor_experience']=True
            if not accepted:
                r['context_token']=None
                return JSONResponse(content=r)
        data=next_context(q,r,inherited);r['context_token']=issue_context(data,r)
        return JSONResponse(content=r)
