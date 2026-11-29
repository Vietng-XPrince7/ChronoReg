"""Acceptance regressions, with the 2026 source's actual column labels."""
import hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from advisor_typed_fees import route as fees
from advisor_public_acceptance import route
from test_advisor_release_intents_v29 import ReleaseIntents
from tuition import SOURCES
from advisor_display import present
from quality_routes import response

class ActualHeader(unittest.TestCase):
 def test_pinned_table_continuation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);ledger=root/'data/versioning/publication_holds.jsonl';ledger.parent.mkdir(parents=True);ledger.write_text('')
   pins={}
   for y,code,header,rate in [(2025,'3','Học phí học lại, cải thiện điểm, tự chọn tự do, bằng kép (đồng/tín chỉ)','924.000'),(2026,'I.3','Học lại, cải thiện, tự chọn, bằng kép (đồng/tín chỉ)','974.000')]:
    text=f'# A. CÁC CHƯƠNG TRÌNH ĐÀO TẠO BẬC ĐẠI HỌC:\n| TT | Khóa tuyển sinh / chương trình | Học phí lần đầu (đồng/tháng) | Học phí lần đầu (đồng/tín chỉ) | {header} | SV thuộc đơn vị đào tạo khác của ĐHQGHN (đồng/tín chỉ) |\n|---|---|---|---|---|---|\n| {code} | CTĐT chuẩn, khóa QH-2023 trở về sau | 3.600.000 | 999.000 | {rate} | 999.000 |\n'
    file=root/f'data/raw/uet/markdown/{y}/fixture.md';file.parent.mkdir(parents=True);file.write_bytes(text.encode());pins[y]=('fixture.md',hashlib.sha256(text.encode()).hexdigest())
   with patch.dict(SOURCES,pins):
    r,ctx=fees(root,'Học lại 4 tín chỉ CTĐT chuẩn K69 năm học 2025–2026 hết bao nhiêu tiền?',{});self.assertIn('3.696.000',r['answer']);self.assertEqual(ctx['retake_quantity'],4)
    r,ctx2=fees(root,'Vẫn 4 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?',ctx);self.assertIn('3.896.000',r['answer']);self.assertIn('200.000',r['answer']);self.assertEqual(len(r['metadata']['advisor_sources']),2)
    r,_=fees(root,'Vẫn 5 tín chỉ đó, sang 2025–2026 tăng thêm bao nhiêu?',ctx2);self.assertIn('xác nhận lại',r['answer'])
    r,_=fees(root,'Vẫn 5 tín chỉ đó, sang 2025–2026 tăng thêm bao nhiêu?',{});self.assertIn('chưa có phạm vi',r['answer']);self.assertFalse(r['metadata']['advisor_sources'])
    ledger.write_text('{"source_path":"data/raw/uet/markdown/2026/fixture.md"}');r,_=fees(root,'Vẫn 4 tín chỉ đó, sang 2026–2027 tăng thêm bao nhiêu?',ctx);self.assertNotIn('3.896.000',r['answer']);self.assertFalse(r['metadata']['advisor_sources'])
 def test_advice_and_display(self):
  for q,goal,word in [('Cho mình hai phương án dự án phân tích dữ liệu với Python trong 3 tuần, đầu ra và tiêu chí','learning_project_options','3 tuần'),('Mình muốn tìm hiểu chương trình ngành Kỹ thuật Robot nhưng chưa biết nên hỏi gì trước.','curriculum_discovery_guidance','khóa tuyển sinh'),('Học phần tiên quyết và học phần song hành khác nhau ở điểm nào?','course_relation_general','đồng thời')]:
   r,_=route(None,q,{});self.assertEqual(r['metadata']['advisor_intent'],goal);self.assertIn(word,r['answer']);self.assertFalse(r['metadata']['advisor_sources'])
  r=response('cô có thể bắt đầu từ một đề tài nhỏ','research_starter_guidance');self.assertIn('Bạn có thể',present(r)['answer'])
  r=response('Kết quả.\n\nCô có thể dùng kết quả để đặt mục tiêu','hypothetical_cpa');r['metadata']['engine_mode']='ADVISOR_SIMULATION';self.assertIn('Bạn có thể',present(r)['answer'])
class Mixed(ReleaseIntents):
 def test_mixed_plan_and_scope(self):
  r,ctx=route(self.root,'Em học HTTT khóa 2025 và muốn theo hướng dữ liệu lớn. Hãy lập kế hoạch tự học 4 tuần song song với các môn phù hợp trong CTĐT, phân biệt môn của trường và kỹ năng tự học.',{});self.assertEqual(r['metadata']['advisor_intent'],'curriculum_learning_plan');self.assertIn('Phân tích dữ liệu lớn',r['answer']);self.assertIn('Tuần 4',r['answer']);self.assertTrue(all('httt' in x['source_path'] for x in r['metadata']['advisor_sources']));self.assertEqual(ctx['cohort'],2025)
  self.assertIsNone(route(self.root,'MSSV 12345678 học HTTT khóa 2025 lập kế hoạch tự học 4 tuần dữ liệu lớn với CTĐT',{}))
