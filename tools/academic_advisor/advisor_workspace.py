"""Local, explicit-confirmation advisor action tracking. No model calls or official decisions."""
import hashlib, json, os, sqlite3, secrets
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from contextlib import closing
from urllib.parse import urlsplit
from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Literal
from workflow import screening

GOALS={'graduation':'Hỗ trợ tốt nghiệp đúng hạn','improvement':'Cải thiện kết quả học tập','daily':'Ưu tiên hỗ trợ trước mắt'}
STATES=('todo','doing','blocked','done')

def canonical(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(obj):return hashlib.sha256(canonical(obj).encode()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def scope_for(roster):
    if not roster.get('students') or not (roster.get('class_short') or roster.get('class_id')):raise ValueError('Chưa có hồ sơ lớp hợp lệ.')
    # Deliberately isolate snapshots (including regenerated demos with reused IDs).
    return digest(roster)

def proposal(roster,goal,days,today=None):
    if goal not in GOALS or type(days) is not int or not 1<=days<=90:raise ValueError('Mục tiêu hoặc thời gian không hợp lệ.')
    today=today or date.today();scope=scope_for(roster);groups,dups=screening(roster['students']);tasks=[]
    def add(key,title,owner,criterion,offset,priority=2,sid=None):
        tasks.append(dict(key=key,title=title,owner=owner,criterion=criterion,due=(today+timedelta(days=min(days,offset))).isoformat(),priority=priority,student_id=sid))
    add('refresh','Đối chiếu hồ sơ kỳ hiện tại','Cố vấn','Xác minh ngày cập nhật, GPA tích lũy độc lập và lịch sử học vụ; ghi rõ dữ liệu còn thiếu.',1,1)
    if dups or groups[3] or any(x[3] for tier in (1,2) for x in groups[tier]):add('repair','Rà dữ liệu thiếu hoặc trùng','Cố vấn','Đối chiếu từng trường thiếu hoặc mã trùng; không suy diễn giá trị còn thiếu.',2,1)
    for rank,(sid,name,flags,missing) in enumerate(groups[1]):
        add('meet:'+sid,'Gặp riêng sinh viên '+sid,'Cố vấn và sinh viên','Xác nhận nhu cầu, bảng điểm mới và thống nhất một bước hỗ trợ; không kết luận cảnh báo từ sàng lọc.',2+rank,1,sid)
        if goal!='daily':add('path:'+sid,'Đối chiếu phương án học tập '+sid,'Cố vấn và sinh viên','Rà môn nợ, CTĐT đúng khóa, tiên quyết và lịch mở lớp; ghi phương án đã xác nhận.',5+rank,2,sid)
    if groups[2]:add('support','Trao đổi với nhóm cần hỗ trợ','Cố vấn','Rà '+str(len(groups[2]))+' hồ sơ có tín hiệu khác; ghi nhu cầu và bước hỗ trợ riêng.',5,2)
    if goal=='graduation':add('graduation','Rà điều kiện tốt nghiệp toàn lớp','Cố vấn','Đối chiếu từng hồ sơ: tín chỉ bắt buộc, chuẩn đầu ra, thời gian đào tạo và quy chế đúng khóa; không dự báo khi thiếu dữ liệu.',max(1,days-2),2)
    if goal=='improvement':
        add('course','Phối hợp giảng viên bộ môn','Cố vấn và giảng viên','Rà học phần khó từ bảng điểm mới; thống nhất hoạt động hỗ trợ phù hợp.',min(7,days),2)
        add('midterm','Đặt mốc đánh giá kết quả học tập','Cố vấn','Thống nhất mốc giữa kỳ thực tế; đối chiếu GPA học kỳ và tín chỉ nợ khi có dữ liệu mới.',max(1,days-1),2)
    add('review','Đánh giá tiến độ và điều chỉnh kế hoạch','Cố vấn','Rà công việc đã hoàn thành, trở ngại còn mở và mốc tiếp theo.',days,3)
    tasks.sort(key=lambda t:(t['priority'],t['due']))
    return dict(scope=scope,goal=goal,label=GOALS[goal],days=days,as_of=today.isoformat(),class_label=str(roster.get('class_short') or roster.get('class_id')),semester=str(roster.get('semester') or 'chưa xác định'),counts={str(i):len(groups[i]) for i in range(1,5)},duplicates=dups,tasks=tasks,draft=True,disclaimer='Mốc do cố vấn chọn, không phải hạn của trường. Hồ sơ demo chưa chứng minh tình trạng học vụ hay tốt nghiệp.')

def storage_path(root):
    base=Path(os.environ['LOCALAPPDATA']) if os.environ.get('LOCALAPPDATA') else Path.home()/'.local'/'share'
    return base/'ChronoReg'/'advisor-workspace'/digest(str(Path(root).resolve()))[:20]/'workspace.sqlite3'

class Store:
    def __init__(self,path):self.path=Path(path)
    def db(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        c=sqlite3.connect(self.path,timeout=10);c.row_factory=sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        c.executescript('''CREATE TABLE IF NOT EXISTS plans(id TEXT PRIMARY KEY,scope TEXT NOT NULL,goal TEXT NOT NULL,created TEXT NOT NULL,body TEXT NOT NULL,UNIQUE(scope,goal));
        CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES plans(id),body TEXT NOT NULL,status TEXT NOT NULL,revision INTEGER NOT NULL DEFAULT 0,note TEXT NOT NULL DEFAULT '',review TEXT,updated TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,task_id TEXT NOT NULL REFERENCES tasks(id),status TEXT NOT NULL,note TEXT NOT NULL,review TEXT,revision INTEGER NOT NULL,at TEXT NOT NULL);''')
        return c
    def save(self,p):
        pid=digest([p['scope'],p['goal']]);stamp=now()
        with closing(self.db()) as c,c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT 1 FROM plans WHERE id=?',(pid,)).fetchone():return pid,False
            c.execute('INSERT INTO plans VALUES(?,?,?,?,?)',(pid,p['scope'],p['goal'],stamp,canonical({k:v for k,v in p.items() if k!='tasks'})))
            for t in p['tasks']:
                tid=digest([pid,t['key']]);c.execute('INSERT INTO tasks(id,plan_id,body,status,updated) VALUES(?,?,?,?,?)',(tid,pid,canonical(t),'todo',stamp))
        return pid,True
    def list(self,scope):
        out=[]
        with closing(self.db()) as c:
            for p in c.execute('SELECT * FROM plans WHERE scope=? ORDER BY created,id',(scope,)):
                d=json.loads(p['body']);d.update(id=p['id'],draft=False,created=p['created']);d['tasks']=[]
                for t in c.execute('SELECT * FROM tasks WHERE plan_id=? ORDER BY rowid',(p['id'],)):
                    d['tasks'].append({**json.loads(t['body']),**{k:t[k] for k in ('id','status','revision','note','review','updated')},'history':[dict(e) for e in c.execute('SELECT status,note,review,revision,at FROM events WHERE task_id=? ORDER BY revision DESC LIMIT 20',(t['id'],))]})
                d['completed']=sum(t['status']=='done' for t in d['tasks']);d['total']=len(d['tasks']);out.append(d)
            archived=c.execute('SELECT COUNT(*) FROM plans WHERE scope<>?',(scope,)).fetchone()[0]
        return {'plans':out,'other_snapshot_plan_count':archived}
    def update(self,scope,tid,revision,status,note,review):
        if status not in STATES or type(revision) is not int or revision<0 or len(note)>1000:raise ValueError('Trạng thái hoặc ghi chú không hợp lệ.')
        note=note.strip()
        if status in ('done','blocked') and not note:raise ValueError('Cần ghi kết quả hoặc trở ngại trước khi lưu.')
        if review is not None:
            try:
                if date.fromisoformat(review).isoformat()!=review:raise ValueError('Noncanonical date')
            except ValueError:raise ValueError('Mốc theo dõi phải là ngày hợp lệ.')
        stamp=now()
        with closing(self.db()) as c,c:
            c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT t.revision FROM tasks t JOIN plans p ON p.id=t.plan_id WHERE t.id=? AND p.scope=?',(tid,scope)).fetchone()
            if not r:raise KeyError('Không tìm thấy công việc trong hồ sơ hiện tại.')
            if r['revision']!=revision:raise RuntimeError('Công việc đã thay đổi; tải lại trước khi lưu.')
            c.execute('UPDATE tasks SET status=?,note=?,review=?,revision=?,updated=? WHERE id=?',(status,note,review,revision+1,stamp,tid))
            c.execute('INSERT INTO events(task_id,status,note,review,revision,at) VALUES(?,?,?,?,?,?)',(tid,status,note,review,revision+1,stamp))
        return revision+1

class PlanRequest(BaseModel):
    goal:Literal['graduation','improvement','daily'];days:int=Field(ge=1,le=90);scope:str=Field(min_length=64,max_length=64)
class ConfirmRequest(PlanRequest):
    confirmation:Literal[True];as_of:str;preview_hash:str=Field(min_length=64,max_length=64)
class UpdateRequest(BaseModel):
    scope:str=Field(min_length=64,max_length=64);task_id:str=Field(min_length=64,max_length=64);revision:int=Field(ge=0);status:Literal['todo','doing','blocked','done'];note:str=Field(default='',max_length=1000);review:str|None=None

def install_workspace(app,roster_loader,root,*,path=None):
    store=Store(path or storage_path(root));token=secrets.token_urlsafe(32)
    def guard(req,write=False,*,page_navigation=False):
        if req.url.hostname not in ('localhost','127.0.0.1','::1'):raise HTTPException(403,'Chỉ hỗ trợ địa chỉ loopback.')
        origin=req.headers.get('origin')
        if origin and origin!=str(req.base_url).rstrip('/'):raise HTTPException(403,'Nguồn yêu cầu không hợp lệ.')
        if req.headers.get('sec-fetch-site')=='cross-site':
            # A top-level document navigation (e.g. link from a chat) is safe:
            # no writes, no cross-origin reads, and framing is denied below.
            # Never grant this exception to any API, fetch, or iframe request.
            navigation=(page_navigation and req.method=='GET' and not origin
                        and req.headers.get('sec-fetch-mode')=='navigate'
                        and req.headers.get('sec-fetch-dest')=='document')
            if not navigation:raise HTTPException(403,'Yêu cầu khác trang bị từ chối.')
        if write and not secrets.compare_digest(req.headers.get('x-advisor-workspace',''),token):raise HTTPException(403,'Thiếu xác nhận phiên làm việc.')
    def current(expected=None):
        r=roster_loader()
        try:s=scope_for(r)
        except ValueError as e:raise HTTPException(409,str(e)) from e
        if expected is not None and expected!=s:raise HTTPException(409,'Hồ sơ đã thay đổi. Tải lại trang; không áp dụng kế hoạch cũ.')
        return r,s
    def response(data):return JSONResponse(data,headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'})
    @app.get('/advisor/workspace')
    def page(req:Request):
        guard(req,page_navigation=True);return HTMLResponse(PAGE.replace('__WORKSPACE_TOKEN__',token),headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"})
    @app.get('/api/advisor/workspace')
    def state(req:Request):
        guard(req,True);r,s=current();return response({'scope':s,'class_label':r.get('class_short') or r.get('class_id'),'semester':r.get('semester'),**store.list(s)})
    @app.post('/api/advisor/workspace/preview')
    def preview(req:Request,body:PlanRequest):
        guard(req,True);r,s=current(body.scope);p=proposal(r,body.goal,body.days);return response({**p,'preview_hash':digest(p)})
    @app.post('/api/advisor/workspace/confirm')
    def confirm(req:Request,body:ConfirmRequest):
        guard(req,True);r,s=current(body.scope);p=proposal(r,body.goal,body.days)
        if body.as_of!=p['as_of'] or body.preview_hash!=digest(p):raise HTTPException(409,'Bản nháp đã thay đổi; xem lại trước khi xác nhận.')
        pid,created=store.save(p);return response({'id':pid,'created':created,**store.list(s)})
    @app.post('/api/advisor/workspace/update')
    def update(req:Request,body:UpdateRequest):
        guard(req,True);_,s=current(body.scope)
        try:v=store.update(s,body.task_id,body.revision,body.status,body.note,body.review)
        except ValueError as e:raise HTTPException(422,str(e)) from e
        except KeyError as e:raise HTTPException(404,'Không tìm thấy công việc trong hồ sơ hiện tại.') from e
        except RuntimeError as e:raise HTTPException(409,str(e)) from e
        return response({'revision':v,**store.list(s)})
    return store

PAGE='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ChronoReg | Lịch công việc cố vấn</title><style>
:root{--paper:#EDEEEA;--surface:#F7F8F5;--pure:#FFFFFF;--ink:#15201C;--muted:#535E59;--border:#D2D6CE;--border-strong:#B8BEB4;--accent:#8A6A2F;--accent-ink:#6D5221;--accent-soft:#F3EEE2;--ok:#3B6B52;--ok-bg:#EDF3EF;--warn:#9C6B2E;--warn-ink:#7E541F;--warn-bg:#F6F0E6;--danger:#8C3A32;--danger-bg:#F6ECEA}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.5 "IBM Plex Sans","Segoe UI",system-ui,sans-serif}
header{background:var(--ink);color:#F2F4F0;padding:14px 24px;display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:2px solid var(--accent)}
header a{color:#D1B172;text-decoration:none;font-weight:600}
header a:hover{text-decoration:underline}
main{max-width:1280px;margin:0 auto;padding:20px 24px 36px}
h1{font-size:23px;margin:6px 0 4px;font-weight:700;letter-spacing:-0.01em}
h2{font-size:17.5px;margin:0 0 8px;font-weight:700}
p{margin:6px 0}
.muted{color:var(--muted);font-size:12.5px}
.mono{font-family:ui-monospace,Consolas,monospace;font-variant-numeric:tabular-nums}
.panel{background:var(--pure);border:1px solid var(--border);border-radius:4px;padding:16px 18px;margin:14px 0}
.panel-top{border-top:3px solid var(--ink)}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:10px 12px;background:var(--surface);border:1px solid var(--border);border-radius:4px;margin:12px 0}
.toolbar label{font-size:12.5px;color:var(--ink);font-weight:500}
.toolbar input[type="search"]{min-width:210px}
button,select,input,textarea{font:inherit;padding:6px 9px;border:1px solid var(--border-strong);border-radius:4px;background:var(--pure);color:var(--ink)}
button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button{background:var(--ink);color:var(--surface);border-color:var(--ink);font-weight:600;font-size:12.5px;cursor:pointer;white-space:nowrap}
button:hover{background:#23332D}
button.btn-sec{background:var(--pure);color:var(--ink);border-color:var(--border-strong);font-weight:500}
button.btn-sec:hover{background:var(--accent-soft);border-color:var(--accent);color:var(--accent-ink)}
button:disabled{opacity:.55;cursor:wait}
label{display:inline-flex;align-items:center;gap:6px}
#notice{color:var(--danger);font-weight:600;white-space:pre-wrap;margin:8px 0}
#notice.ok{color:var(--ok)}
.summary-strip{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--border);border-radius:4px;background:var(--surface);margin:10px 0}
.summary-cell{padding:10px 14px;border-right:1px solid var(--border)}
.summary-cell:last-child{border-right:0}
.summary-cell span{display:block;font-size:11.5px;color:var(--muted)}
.summary-cell strong{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}
progress{width:100%;height:8px;accent-color:var(--ok);margin-bottom:8px}
.table-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:4px;background:var(--pure)}
table.sched{width:100%;border-collapse:collapse;font-size:13px;min-width:960px}
table.sched th{background:var(--surface);text-align:left;padding:9px 10px;font-size:12px;font-weight:600;color:var(--ink);border-bottom:1px solid var(--border-strong);white-space:nowrap}
table.sched td{padding:10px;border-bottom:1px solid var(--border);vertical-align:top}
table.sched tbody tr{border-left:3px solid var(--border-strong)}
table.sched tbody tr.p1{border-left-color:var(--danger)}
table.sched tbody tr.p2{border-left-color:var(--accent)}
table.sched tbody tr.p3{border-left-color:var(--border-strong)}
table.sched tbody tr.is-done{border-left-color:var(--ok);background:#FAFBF9}
table.sched tbody tr.is-overdue:not(.is-done){background:#FDF8F7}
table.sched tbody tr:hover td{background:var(--surface)}
.date-main{font-weight:600;white-space:nowrap;font-size:13px}
.date-sub{font-size:11.5px;color:var(--muted);margin-top:2px;white-space:nowrap}
.date-sub.overdue{color:var(--danger);font-weight:600}
.date-sub.soon{color:var(--warn-ink);font-weight:600}
.date-sub.done{color:var(--ok)}
.prio-tag{display:inline-block;font-size:11.5px;font-weight:600;padding:2px 6px;border-radius:3px;white-space:nowrap}
.prio-1{color:var(--danger);background:var(--danger-bg)}
.prio-2{color:var(--accent-ink);background:var(--accent-soft)}
.prio-3{color:var(--muted);background:var(--surface)}
.task-title{font-weight:600;color:var(--ink);margin-bottom:2px}
.task-owner{font-size:12px;color:var(--muted)}
.task-crit{font-size:12.5px;color:#2D3833;line-height:1.45;min-width:220px}
.cell-stack{display:flex;flex-direction:column;gap:6px}
.cell-stack select,.cell-stack input[type="date"]{width:100%;font-size:12.5px;padding:5px 7px}
textarea.note-box{width:100%;min-width:200px;min-height:54px;font-size:12.5px;padding:6px 8px;resize:vertical}
.row-actions{display:flex;gap:6px;align-items:center;margin-top:6px;flex-wrap:wrap}
details.hist{margin-top:6px;font-size:12px}
details.hist summary{cursor:pointer;color:var(--accent-ink);font-weight:500}
details.hist p{margin:3px 0;color:var(--muted);font-size:11.5px}
.empty-row{text-align:center;padding:22px;color:var(--muted)}
@media (max-width:860px){main{padding:14px}.summary-strip{grid-template-columns:repeat(2,1fr)}.summary-cell:nth-child(2n){border-right:0}.summary-cell:nth-child(-n+2){border-bottom:1px solid var(--border)}}
</style><header><div><a href="/">← Trợ lý học tập</a> &nbsp;/&nbsp; Lịch công việc cố vấn</div><span class="mono" style="font-size:12px;color:#B6C0BB">Lịch theo ngày/tháng/năm</span></header><main><h1>Bảng lịch kế hoạch hỗ trợ sinh viên</h1><p id="scope" class="muted"></p><p class="muted">Chỉ lưu cục bộ trên máy này. Nguồn hồ sơ: dữ liệu mẫu. Không thay thế quyết định học vụ; không nhập thông tin nhạy cảm vào ghi chú; không tự gửi tin nhắn.</p><div id="notice" role="status"></div><section class="panel panel-top"><h2>Tạo lịch kế hoạch đề xuất</h2><div class="controls"><label>Mục tiêu <select id="goal"><option value="graduation">Tốt nghiệp đúng hạn</option><option value="improvement">Cải thiện học tập</option><option value="daily">Ưu tiên hỗ trợ</option></select></label><label>Khoảng thời gian (ngày) <input id="days" type="number" min="1" max="90" value="14"></label><button id="preview">Xem đề xuất</button></div><div id="draft"></div></section><section id="plans"></section><p class="muted">Mỗi mục tiêu có một kế hoạch trên mỗi ảnh chụp hồ sơ. Khi dữ liệu đổi, kế hoạch cũ được cách ly.</p></main><script>
const token='__WORKSPACE_TOKEN__', base='/api/advisor/workspace';let scope=null;const $=id=>document.getElementById(id);const el=(tag,text,parent,cls)=>{const x=document.createElement(tag);if(text!==null)x.textContent=text;if(cls)x.className=cls;if(parent)parent.append(x);return x};
const STATUS_LABELS={todo:'Chưa làm',doing:'Đang làm',blocked:'Có trở ngại',done:'Hoàn thành'};
const STATUS_RANK={todo:0,doing:1,blocked:2,done:3};
const PRIO_LABELS={1:'P1 Khẩn',2:'P2 Chuẩn',3:'P3 Định kỳ'};
const DAY_NAMES=['CN','T2','T3','T4','T5','T6','T7'];
function todayIso(){return new Date().toLocaleDateString('sv-SE')}
function fmtDateVN(iso){if(!iso||!/^\d{4}-\d{2}-\d{2}$/.test(iso))return iso||'—';const [y,m,d]=iso.split('-');const dt=new Date(Number(y),Number(m)-1,Number(d));return DAY_NAMES[dt.getDay()]+', '+d+'/'+m+'/'+y}
function dueMeta(iso,status){if(status==='done')return{text:'Đã hoàn thành',cls:'done',overdue:false};if(!iso)return{text:'',cls:'',overdue:false};const t=todayIso();const d1=new Date(t+'T00:00:00'),d2=new Date(iso+'T00:00:00');const diff=Math.round((d2-d1)/86400000);if(diff<0)return{text:'Quá hạn '+Math.abs(diff)+' ngày',cls:'overdue',overdue:true};if(diff===0)return{text:'Đến hạn hôm nay',cls:'soon',overdue:false};if(diff<=2)return{text:'Còn '+diff+' ngày',cls:'soon',overdue:false};return{text:'Còn '+diff+' ngày',cls:'',overdue:false}}
function setNotice(msg,isOk=false){const n=$('notice');n.textContent=msg||'';n.className=isOk?'ok':''}
async function api(suffix='',body){const r=await fetch(base+suffix,{method:body?'POST':'GET',headers:{'Content-Type':'application/json','X-Advisor-Workspace':token},body:body?JSON.stringify(body):undefined,cache:'no-store'});const d=await r.json();if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:'Dữ liệu không hợp lệ.');return d}
async function act(button,fn){button.disabled=true;setNotice('');try{await fn()}catch(e){setNotice(e.message,false)}finally{button.disabled=false}}
function sortTasks(list,mode){const arr=[...list];arr.sort((a,b)=>{if(mode==='due_desc')return (b.due||'').localeCompare(a.due||'')||(a.priority-b.priority);if(mode==='prio_asc')return (a.priority-b.priority)||(a.due||'').localeCompare(b.due||'');if(mode==='status_asc')return ((STATUS_RANK[a.status]??9)-(STATUS_RANK[b.status]??9))||(a.due||'').localeCompare(b.due||'');if(mode==='review_asc'){const ra=a.review||'9999-12-31',rb=b.review||'9999-12-31';return ra.localeCompare(rb)||(a.due||'').localeCompare(b.due||'')}return (a.due||'').localeCompare(b.due||'')||(a.priority-b.priority)});return arr}
function buildDraftTable(d,root){
  const wrap=el('div',null,root,'table-wrap');const tbl=el('table',null,wrap,'sched');
  const thead=el('thead',null,tbl);const hr=el('tr',null,thead);
  for(const h of ['Ngày dự kiến','Ưu tiên','Công việc & đối tượng','Yêu cầu cần thực hiện'])el('th',h,hr);
  const tbody=el('tbody',null,tbl);
  const sorted=sortTasks(d.tasks,'due_asc');
  for(const t of sorted){
    const tr=el('tr',null,tbody,'p'+(t.priority||2));
    const tdDate=el('td',null,tr);el('div',fmtDateVN(t.due),tdDate,'date-main mono');const meta=dueMeta(t.due,'todo');el('div',meta.text,tdDate,'date-sub '+meta.cls);
    const tdPrio=el('td',null,tr);el('span',PRIO_LABELS[t.priority]||'P2 Chuẩn',tdPrio,'prio-tag prio-'+(t.priority||2));
    const tdTitle=el('td',null,tr);el('div',t.title,tdTitle,'task-title');el('div','Phụ trách: '+t.owner+(t.student_id?' | MSSV: '+t.student_id:''),tdTitle,'task-owner');
    const tdCrit=el('td',null,tr);el('div',t.criterion,tdCrit,'task-crit');
  }
}
function render(d){
  const root=$('plans');root.replaceChildren();
  if(d.other_snapshot_plan_count)el('p',d.other_snapshot_plan_count+' kế hoạch thuộc ảnh chụp hồ sơ khác đang được cách ly.',root,'muted');
  if(!d.plans.length){el('p','Chưa có kế hoạch đã xác nhận. Hãy bấm "Xem đề xuất" ở trên để lập bảng lịch.',root,'muted');return}
  for(const p of d.plans){
    const panel=el('article',null,root,'panel');
    el('h2',p.label,panel);
    const strip=el('div',null,panel,'summary-strip');
    const today=todayIso();
    const p1Count=p.tasks.filter(t=>t.priority===1&&t.status!=='done').length;
    const overdueCount=p.tasks.filter(t=>t.status!=='done'&&t.due&&t.due<today).length;
    for(const [lbl,val] of [['Tổng công việc',p.total],['Đã hoàn thành',p.completed+'/'+p.total],['Việc khẩn (P1)',p1Count],['Quá hạn',overdueCount]]){
      const c=el('div',null,strip,'summary-cell');el('span',lbl,c);el('strong',String(val),c);
    }
    const bar=el('progress',null,panel);bar.max=p.total;bar.value=p.completed;
    const tb=el('div',null,panel,'toolbar');
    const lSort=el('label','Sắp xếp ',tb);const selSort=el('select',null,lSort);
    for(const [k,v] of [['due_asc','Ngày đến hạn (gần nhất trước)'],['due_desc','Ngày đến hạn (xa nhất trước)'],['prio_asc','Ưu tiên (P1 → P3)'],['status_asc','Trạng thái công việc'],['review_asc','Ngày gặp lại']])el('option',v,selSort).value=k;
    const lSt=el('label','Trạng thái ',tb);const selSt=el('select',null,lSt);
    for(const [k,v] of [['all','Tất cả'],['todo','Chưa làm'],['doing','Đang làm'],['blocked','Có trở ngại'],['done','Hoàn thành'],['overdue','Quá hạn']])el('option',v,selSt).value=k;
    const lPr=el('label','Mức ưu tiên ',tb);const selPr=el('select',null,lPr);
    for(const [k,v] of [['all','Tất cả mức'],['1','P1 Khẩn'],['2','P2 Chuẩn'],['3','P3 Định kỳ']])el('option',v,selPr).value=k;
    const lQ=el('label','Tìm ',tb);const qIn=el('input',null,lQ);qIn.type='search';qIn.placeholder='MSSV, công việc, yêu cầu...';
    const wrap=el('div',null,panel,'table-wrap');const tbl=el('table',null,wrap,'sched');
    const thead=el('thead',null,tbl);const hr=el('tr',null,thead);
    for(const h of ['Ngày / Tháng / Năm','Ưu tiên','Công việc & phụ trách','Yêu cầu thực hiện','Trạng thái & gặp lại','Ghi nhận kết quả & lưu'])el('th',h,hr);
    const tbody=el('tbody',null,tbl);
    function drawRows(){
      tbody.replaceChildren();
      const q=(qIn.value||'').trim().toLowerCase(),stF=selSt.value,prF=selPr.value;
      let rows=sortTasks(p.tasks,selSort.value).filter(t=>{
        if(stF==='overdue'){if(!(t.status!=='done'&&t.due&&t.due<today))return false}
        else if(stF!=='all'&&t.status!==stF)return false;
        if(prF!=='all'&&String(t.priority)!==prF)return false;
        if(q){const hay=(t.title+' '+t.criterion+' '+t.owner+' '+(t.student_id||'')+' '+(t.note||'')).toLowerCase();if(!hay.includes(q))return false}
        return true;
      });
      if(!rows.length){const tr=el('tr',null,tbody);const td=el('td','Không có công việc nào khớp bộ lọc hiện tại.',tr,'empty-row');td.colSpan=6;return}
      for(const t of rows){
        const meta=dueMeta(t.due,t.status);
        const cls=['p'+(t.priority||2)];if(t.status==='done')cls.push('is-done');if(meta.overdue)cls.push('is-overdue');
        const tr=el('tr',null,tbody,cls.join(' '));
        const tdDate=el('td',null,tr);el('div',fmtDateVN(t.due),tdDate,'date-main mono');el('div',meta.text,tdDate,'date-sub '+meta.cls);
        if(t.review)el('div','Gặp lại: '+fmtDateVN(t.review),tdDate,'date-sub mono');
        const tdPrio=el('td',null,tr);el('span',PRIO_LABELS[t.priority]||'P2 Chuẩn',tdPrio,'prio-tag prio-'+(t.priority||2));
        const tdTask=el('td',null,tr);el('div',t.title,tdTask,'task-title');el('div','Phụ trách: '+t.owner,tdTask,'task-owner');
        if(t.student_id)el('div','MSSV: '+t.student_id,tdTask,'task-owner mono');
        const tdCrit=el('td',null,tr);el('div',t.criterion,tdCrit,'task-crit');
        const tdCtrl=el('td',null,tr);const stack=el('div',null,tdCtrl,'cell-stack');
        const select=el('select',null,stack);select.setAttribute('aria-label','Trạng thái công việc');
        for(const [v,lbl] of Object.entries(STATUS_LABELS)){const o=el('option',lbl,select);o.value=v}
        select.value=t.status;
        const review=el('input',null,stack);review.type='date';review.value=t.review||'';review.title='Mốc gặp lại';review.setAttribute('aria-label','Mốc gặp lại');
        const tdNote=el('td',null,tr);const note=el('textarea',null,tdNote,'note-box');note.value=t.note;note.maxLength=1000;note.placeholder='Kết quả hoặc trở ngại (bắt buộc khi hoàn thành/bị chặn)';note.setAttribute('aria-label','Ghi nhận công việc');
        const actRow=el('div',null,tdNote,'row-actions');
        const save=el('button','Lưu cập nhật',actRow);
        save.onclick=()=>act(save,async()=>{await api('/update',{scope,task_id:t.id,revision:t.revision,status:select.value,note:note.value,review:review.value||null});await load();setNotice('Đã lưu cập nhật.',true)});
        if(t.history.length){
          const details=el('details',null,tdNote,'hist');el('summary','Lịch sử ('+t.history.length+')',details);
          for(const h of t.history)el('p',h.at+' — '+(STATUS_LABELS[h.status]||h.status)+': '+(h.note||'Không có ghi chú'),details);
        }
      }
    }
    selSort.onchange=drawRows;selSt.onchange=drawRows;selPr.onchange=drawRows;qIn.oninput=drawRows;
    drawRows();
  }
}
async function load(){const d=await api();scope=d.scope;$('scope').textContent='Lớp '+d.class_label+' | '+(d.semester||'Kỳ chưa xác định');render(d)}
$('preview').onclick=()=>act($('preview'),async()=>{const goal=$('goal').value,days=Number($('days').value);const d=await api('/preview',{scope,goal,days});const root=$('draft');root.replaceChildren();el('h2',d.label+' — bản nháp lịch ('+d.tasks.length+' đầu việc)',root);el('p',d.disclaimer,root,'muted');buildDraftTable(d,root);const row=el('div',null,root,'row-actions');row.style.marginTop='10px';const confirm=el('button','Xác nhận lưu lịch kế hoạch',row);confirm.onclick=()=>act(confirm,async()=>{const r=await api('/confirm',{scope:d.scope,goal:d.goal,days:d.days,as_of:d.as_of,preview_hash:d.preview_hash,confirmation:true});root.replaceChildren();await load();setNotice(r.created?'Đã lưu kế hoạch vào bảng lịch.':'Đã có kế hoạch cho mục tiêu này; giữ nguyên tiến độ.',true)})});load().catch(e=>setNotice(e.message,false));
</script></html>'''
