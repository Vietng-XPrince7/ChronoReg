import unittest,tempfile,json,hashlib,io
from pathlib import Path
from unittest.mock import MagicMock
from advisor_structured_corpus import periods,curriculum_scope,get
from advisor_grounded_answer import public_query,Evidence
from reference_knowledge import ReferenceLibrary
from probe_local_synthesis import payload,measure,MODEL
class ScopeRuntime(unittest.TestCase):
 def test_multiple_academic_periods(self):
  self.assertEqual(periods('Học phí năm học 2023-2024 và 2025–2026'),({2023,2025},True))
  self.assertEqual(periods('Học phí 2022 đến 2026'),(set(range(2022,2027)),False))
  self.assertEqual(periods('Học phí năm 2023 và 2025'),({2023,2025},False))
 def test_public_vs_private(self):
  self.assertIsNotNone(public_query('UET quy đổi điểm xét tuyển năm 2025 như thế nào?',{}))
  self.assertIsNone(public_query('Đổi điểm cho sinh viên trong hồ sơ',{}))
  self.assertIsNone(public_query('Quy đổi điểm xét tuyển cho MSSV 24020001',{}))
 def test_alias_and_multiple_cohorts(self):
  self.assertEqual(curriculum_scope('Chuẩn đầu ra ngành Kỹ thuật viễn thông khóa 2025')[1],{2025})
  self.assertEqual(curriculum_scope('So sánh CTĐT ngành Kỹ thuật cơ điện tử khóa 2025 và 2026')[1],{2025,2026})
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);rows=[]
   for year in (2024,2025,2026):
    rel=f'data/raw/uet/markdown/curricula/mechatronics-engineering-QH-{year}.md';p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(f'# Chương trình đào tạo Kỹ thuật cơ điện tử\nKhối kiến thức của chương trình bao gồm toán học ứng dụng và vật lý kỹ thuật năm {year}.\n',encoding='utf8');rows.append({'content_path':rel,'program_identifier':'mechatronics-engineering','cohort_from':year,'cohort_to':year,'content_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'doc_id':str(year)})
   p=root/'data/raw/uet/curricula/catalog.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps({'records':rows}),encoding='utf8');p=root/'data/versioning/publication_holds.jsonl';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('')
   lib=ReferenceLibrary(root);hits,d=get(lib).search(lib,'So sánh chương trình đào tạo Kỹ thuật cơ điện tử khóa 2025 và 2026 về khối kiến thức');self.assertEqual({x.cohort_from for x in hits},{2025,2026});self.assertEqual(d['requested_cohorts'],[2025,2026]);self.assertEqual(d['requested_years'],[])
 def test_probe_stream_and_citations(self):
  e=Evidence('Học bổng','Học bổng hỗ trợ đề tài nghiên cứu khoa học.','fixture.md','a'*64,None,'archived_reference');q='Học bổng nghiên cứu?';body=payload(MODEL,q,[e],True);full=payload(MODEL,q,[e]);self.assertLess(len(json.dumps(body,ensure_ascii=False)),len(json.dumps(full,ensure_ascii=False)));self.assertFalse(body['think'])
  content=json.dumps({'claims':[{'text':e.text,'id':'P1'}],'missing':''},ensure_ascii=False)
  for reason in ('stop','length'):
   data=[{'message':{'content':content},'done':False},{'done':True,'done_reason':reason,'eval_count':10,'eval_duration':2000000000}];op=MagicMock();op.open.return_value.__enter__.return_value=io.BytesIO(('\n'.join(json.dumps(x,ensure_ascii=False) for x in data)+'\n').encode());row=measure(op,body,[e],q,10);self.assertEqual(row['status'],'CONTRACT_PASS_NOT_SEMANTIC_APPROVAL' if reason=='stop' else 'INCOMPLETE');self.assertEqual(row['tokens_per_s'],5);self.assertEqual(op.open.call_args.args[0].full_url,'http://127.0.0.1:11434/api/chat')
if __name__=='__main__':unittest.main()
