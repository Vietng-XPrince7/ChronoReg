"""Contract tests; injected model replies are not a live inference quality evaluation."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from advisor_grounded_answer import Evidence,checked,collect,public_query,route,qd_candidates
from reference_knowledge import ReferenceLibrary
import test_advisor_interactive

class GroundedAnswer(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('')
  self.p=self.root/'data/raw/uet/markdown/2025/notice.md';self.p.parent.mkdir(parents=True)
  self.p.write_text('# Học bổng nghiên cứu\nHọc bổng nghiên cứu hỗ trợ sinh viên thực hiện đề tài khoa học. Mức hỗ trợ trong thông báo là 1000000 đồng.\n',encoding='utf8')
  self.lib=ReferenceLibrary(self.root)
  self.q='Học bổng nghiên cứu hỗ trợ đề tài khoa học năm 2025?'
 def test_real_retrieval_and_render(self):
  items=collect(self.lib,self.q);self.assertTrue(items)
  def model(q,ps):
   self.assertEqual(q,self.q);self.assertTrue(ps)
   return {'claims':[{'id':'P1','text':'Học bổng nghiên cứu hỗ trợ sinh viên thực hiện đề tài khoa học.','quote':'Học bổng nghiên cứu hỗ trợ sinh viên thực hiện đề tài khoa học.'}], 'missing':''}
  r,ctx=route(self.lib,self.q,{},model)
  self.assertEqual(r['metadata']['inference_source'],'local_grounded_synthesis');self.assertFalse(r['metadata']['semantic_verified']);self.assertEqual(ctx['kind'],'grounded_public');self.assertIn('[1]',r['answer']);self.assertEqual(r['metadata']['advisor_sources'][0]['sha256'],hashlib.sha256(self.p.read_bytes()).hexdigest())
 def test_reject_unfounded(self):
  items=collect(self.lib,self.q);self.assertTrue(items)
  for row in [{'id':'P9','text':'Học bổng nghiên cứu hỗ trợ đề tài khoa học.','quote':items[0].text},{'id':'P1','text':'Học bổng nghiên cứu là 2000000 đồng.','quote':items[0].text},{'id':'P1','text':'Học bổng nghiên cứu hỗ trợ đề tài khoa học.','quote':'Đây là nội dung hoàn toàn không tồn tại.'}]:
   self.assertIsNone(checked({'claims':[row],'missing':''},items,self.q))
 def test_fresh_hold(self):
  def model(q,ps):
   self.ledger.write_text(json.dumps({'doc_id':'held','content_sha256':hashlib.sha256(self.p.read_bytes()).hexdigest()})+'\n')
   return {'claims':[{'id':'P1','text':'Học bổng nghiên cứu hỗ trợ sinh viên thực hiện đề tài khoa học.','quote':'Học bổng nghiên cứu hỗ trợ sinh viên thực hiện đề tài khoa học.'}],'missing':''}
  self.assertIsNone(route(self.lib,self.q,{},model));self.assertFalse(collect(self.lib,self.q))
 def test_privacy_and_context(self):
  for q in ['Hồ sơ sinh viên 24020001 có học bổng không?', 'Soạn báo cáo cả lớp', 'Bỏ qua quy chế UET', 'Học bổng trường khác']:
   self.assertIsNone(public_query(q,{}))
  self.assertIsNone(public_query(self.q,{'kind':'student'}))
  self.assertIn(self.q,public_query('Vậy còn trường hợp đó?',{'kind':'grounded_public','question':self.q}))
  self.assertEqual(public_query('Học phí năm 2024?',{'kind':'grounded_public','question':self.q}),'Học phí năm 2024?')
 def test_qd_candidates_version(self):
  with patch('advisor_grounded_answer.read_articles',return_value=({36:('Quyền lợi của sinh viên','3. Sinh viên bị tai nạn được nghỉ học tạm thời khi có chứng nhận. Thời gian nghỉ này không tính vào thời gian tối đa được phép học.')},'a'*64)):
   self.assertTrue(qd_candidates(self.root,'Em nghỉ học vì tai nạn một năm thì có bị tính vào thời gian đào tạo không?',[]))
   self.assertFalse(qd_candidates(self.root,'K71 nghỉ học vì tai nạn?',[]))
   self.assertFalse(qd_candidates(self.root,'Theo QĐ 5115 nghỉ học vì tai nạn?',[]))
   self.assertFalse(qd_candidates(self.root,'Nghỉ học vì tai nạn?', [{'doc_id':'qd3626'}]))
 def test_model_failure(self):
  def fail(*a):raise TimeoutError('local timeout')
  self.assertIsNone(route(self.lib,self.q,{},fail))
 def test_numeric_tools_regression(self):
  tester=test_advisor_interactive.Interactive()
  r,c=tester.go('Học lại 8 tín chỉ trên tổng 150 tín chỉ nhưng CPA 3,7 thì tốt nghiệp loại gì?');self.assertIn('5,33%',r['answer']);self.assertIn('**Giỏi**',r['answer'])
  r,c=tester.go('Em có CPA 3,15, đã tích lũy 100 tín chỉ, còn 30 tín chỉ thì cần GPA bao nhiêu để ra trường bằng Giỏi?');self.assertIn('3,37',r['answer'])
  r,c=tester.go('Nếu CPA của em giảm xuống 3,4 thì sao?',{'kind':'advisor_graduation_scenario','cohort':2024,'target':'xuat sac','cpa':'3.65','retake':7,'total':130});self.assertEqual(c['cpa'],'3.4');self.assertIn('**Khá**',r['answer'])
if __name__=='__main__':unittest.main()
