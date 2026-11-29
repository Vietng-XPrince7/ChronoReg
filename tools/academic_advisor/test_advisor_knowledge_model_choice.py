import os,unittest
from unittest.mock import patch
from advisor_knowledge_use import advice_model,ADVICE_MODELS,payload,validate,completed_prefix,OLLAMA_TAG

class KnowledgeModelChoice(unittest.TestCase):
 def test_model_allowlist(self):
  for value in ADVICE_MODELS:
   with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':value}):
    self.assertEqual(payload('Giải thích lập trình','',[])['model'],value)
  with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':'https://external.invalid'}):self.assertEqual(advice_model(),OLLAMA_TAG)
 def test_technical_vocabulary(self):
  a='Danh sách liên kết lưu các phần tử theo thứ tự. Mỗi nút bắt buộc phải có liên kết tới nút tiếp theo hoặc giá trị rỗng.'
  self.assertIsNotNone(validate({'advice':a,'ids':[]},'Giải thích danh sách liên kết',[]))
 def test_official_boundary(self):
  for a in ('Sinh viên được phép đăng ký học lại mọi môn mà không cần hỏi ai.','Sinh viên bắt buộc phải tốt nghiệp trong vòng hai năm.','UET cho phép mọi sinh viên bỏ qua tất cả điều kiện học tập.','Danh sách sinh viên đang được lưu lại trong hồ sơ sinh viên.'):
   self.assertIsNone(validate({'advice':a,'ids':[]},'Nên học gì?',[]),a)
 def test_unsupported_percentage(self):
  a='Python giúp tăng năng suất lên 50% so với các ngôn ngữ lập trình khác.';d={}
  self.assertIsNone(validate({'advice':a,'ids':[]},'Nên học Python?',[],d));self.assertEqual(d['validation_reason'],'unsupported_percentage')
  a='Ví dụ, giả sử 50% số phần tử đã được xử lý thì còn lại một nửa.'
  self.assertIsNotNone(validate({'advice':a,'ids':[]},'Giải thích phần trăm',[]))
 def test_no_dangling_list(self):
  self.assertEqual(completed_prefix('Học từng phần.\n2.'),'Học từng phần.')
  self.assertEqual(completed_prefix('Học từng phần.\n2. Tiếp tục'),'Học từng phần.')
