import io,json,os,time,unittest
from unittest.mock import MagicMock,patch
import advisor_knowledge_use as k
import advisor_interactive_budget as b
import launch_preflight as lp

class CompactRuntime(unittest.TestCase):
 def test_compact_and_legacy(self):
  for name in k.ADVICE_MODELS:
   with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':name}):
    p=k.payload('Giải thích SQL', '', [])
    self.assertFalse(p['think']);self.assertEqual(p['model'],name)
    self.assertEqual(p['options']['num_predict'],220 if name==lp.ADVICE_MODEL else 520)
    if name==lp.ADVICE_MODEL:self.assertEqual(p['options']['temperature'],0)
 def test_pinned_model(self):
  self.assertEqual(lp.ADVICE_MODEL,'qwen3.5:4b-q4_K_M')
  self.assertEqual(lp.ADVICE_DIGEST,'d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04')
 def test_cold_budget_isolated(self):
  for mode,calls,finished,expected in [('general',0,False,75),('hybrid',0,False,25),('source_plus_advice',0,False,25),('general',1,False,25),('general',0,True,25)]:
   now=time.monotonic();token=b.CURRENT.set(b.Budget(now,now+25,calls=calls,public_synthesis_finished=finished))
   try:
    op=MagicMock();op.open.return_value.__enter__.return_value=io.BytesIO(b'{"message":{"content":"A response"},"done_reason":"stop"}')
    with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':lp.ADVICE_MODEL}),patch.object(k.urllib.request,'build_opener',return_value=op):
     diag={'knowledge_mode':mode};result=k.infer('SQL', '', [],diag)
     self.assertAlmostEqual(b.CURRENT.get().deadline-now,expected)
     if finished:self.assertIsNone(result);op.open.assert_not_called()
     else:self.assertIsNotNone(result);self.assertLessEqual(op.open.call_args.kwargs['timeout'],expected);self.assertGreater(op.open.call_args.kwargs['timeout'],expected-2)
   finally:b.CURRENT.reset(token)
 def test_timeout_diagnostic(self):
  with patch.object(k.urllib.request,'build_opener') as opener:
   opener.return_value.open.side_effect=TimeoutError();d={}
   self.assertIsNone(k.infer('SQL','',[],d));self.assertEqual(d['runtime_error'],'timeout')
 def test_validator_keeps_policy_and_percentage_guard(self):
  for a in ('UET cho phép mọi sinh viên bỏ qua tất cả điều kiện học tập.','Python giúp tăng năng suất lên 50% so với ngôn ngữ khác.','Danh sách sinh viên đang được lưu lại trong hồ sơ sinh viên.'):
   self.assertIsNone(k.validate({'advice':a,'ids':[]},'Nên học gì?',[]))
 def test_expired_budget_not_extended(self):
  now=time.monotonic();t=b.CURRENT.set(b.Budget(now-30,now-5))
  try:
   b.allow_general_advice_cold_start();self.assertLess(b.CURRENT.get().deadline,now)
  finally:b.CURRENT.reset(t)
