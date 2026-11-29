import io,json,unittest
from unittest.mock import patch,MagicMock
from advisor_grounded_answer import Evidence,infer,synthesis_payload,SYNTHESIS_MODEL,checked
from local_slm import OLLAMA_TAG
class FastSynthesis(unittest.TestCase):
 def setUp(self):
  self.q='Điều kiện học bổng năm 2024 và 2026?'
  self.items=[Evidence('Quốc hiệu — Quy định — Điều 4 [nhãn năm: 2024]','Học bổng xét theo kết quả học tập và rèn luyện.','2024.md','a'*64,None,'archived_reference'),Evidence('Điều 5 [nhãn năm: 2026]','Học bổng yêu cầu sinh viên có kết quả học tập đạt loại khá.','2026.md','b'*64,None,'archived_reference')]
 def test_payload(self):
  body=synthesis_payload(self.q,self.items);self.assertEqual(body['model'],OLLAMA_TAG);self.assertEqual(SYNTHESIS_MODEL,OLLAMA_TAG);self.assertEqual(body['options']['num_predict'],420);self.assertNotIn('num_gpu',body['options']);self.assertFalse(body['stream']);self.assertEqual(body['format']['properties']['claims']['items']['properties']['id']['enum'],['P1','P2']);self.assertEqual([s['text'] for s in json.loads(body['messages'][1]['content'])['sources']],[e.text for e in self.items]);self.assertIn('2024',body['messages'][1]['content']);self.assertIn('2026',body['messages'][1]['content'])
 def wire(self,content,reason='stop'):
  op=MagicMock();op.open.return_value.__enter__.return_value=io.BytesIO(json.dumps({'done_reason':reason,'message':{'content':content},'eval_count':50,'eval_duration':1000000000,'prompt_eval_duration':2000000000}).encode());diag={}
  with patch('advisor_grounded_answer.urllib.request.build_opener',return_value=op):obj=infer(self.q,self.items,diag)
  self.assertEqual(op.open.call_args.args[0].full_url,'http://127.0.0.1:11434/api/chat');self.assertEqual(diag['synthesis_model'],OLLAMA_TAG);return obj,diag
 def test_complete(self):
  obj,d=self.wire(json.dumps({'claims':[{'text':self.items[0].text,'id':'P1'}],'missing':''}));self.assertTrue(checked(obj,self.items,self.q));self.assertEqual(d['eval_count'],50);self.assertEqual(d['prompt_eval_duration_ms'],2000)
 def test_invalid_and_truncated(self):
  for content,reason,outcome in [('not json','stop','invalid_model_json'),('{}','stop','invalid_model_contract'),('{','length','model_output_incomplete'),(json.dumps({'claims':[{'text':'test','id':'P3'}],'missing':''}),'stop','invalid_model_citation')]:
   obj,d=self.wire(content,reason);self.assertIsNone(obj);self.assertEqual(d['outcome'],outcome)
 def test_unsupported_numbers(self):
  obj,d=self.wire(json.dumps({'claims':[{'text':'Học bổng 999 triệu đồng.','id':'P1'}],'missing':''}));self.assertIsNone(checked(obj,self.items,self.q))
if __name__=='__main__':unittest.main()
