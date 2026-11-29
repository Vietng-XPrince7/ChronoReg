import unittest,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
from advisor_document_overview import route,postgraduate_conditions,research_overview,public_scope,RESEARCH_ARCHIVES
from advisor_public_sections import PG,gitblob
from advisor_knowledge_use import requested_minutes,planned_minutes,payload,validate

MASTER='UET năm 2026 có yêu cầu gì về văn bằng và ngoại ngữ đối với người dự tuyển thạc sĩ?'
DOCTOR='Điều kiện dự tuyển tiến sĩ UET năm 2026 là gì?'
RESEARCH='Sinh viên UET muốn tham gia đề tài nghiên cứu khoa học cần tìm hướng dẫn ở đâu và có những yêu cầu nào trong tài liệu lưu trữ?'
PG_TEXT=r'''Nghiên cứu sinh phải hoàn thành CTĐT trong 4 năm. I. TUYỂN SINH BẬC THẠC SĨ Danh mục các ngành. 1\. Đối tượng và điều kiện dự tuyển a. Yêu cầu về chuyên môn Đã tốt nghiệp đại học ngành phù hợp; hạng tốt nghiệp từ khá trở lên hoặc có công bố khoa học liên quan. Lưu ý: o Văn bằng nước ngoài phải được công nhận. b. Yêu cầu về ngoại ngữ Thí sinh có năng lực tiếng Anh từ Bậc 3 trở lên. \- Bằng tốt nghiệp ngành ngôn ngữ tiếng Anh; \- Chứng chỉ trong thời hạn 2 năm. c. Yêu cầu khác Có đủ sức khỏe để học tập. 2\. Phương thức tuyển sinh: Xét tuyển. II. TUYỂN SINH BẬC TIẾN SĨ Danh mục ngành. 1\. Đối tượng, điều kiện tuyển sinh a) Yêu cầu chung đối với người dự tuyển: \- Đã tốt nghiệp thạc sĩ hoặc tốt nghiệp đại học chính quy hạng Giỏi trở lên ngành phù hợp. \- Có đề cương nghiên cứu và thư giới thiệu. b) Người dự tuyển là công dân Việt Nam phải có chứng chỉ Bậc 4 trở lên. c) Người dự tuyển là công dân nước ngoài phải đạt tiếng Việt Bậc 4. 2\. Phương thức tuyển sinh: Xét tuyển.'''
RESEARCH_TEXT='''# Thông báo về hoạt động sinh viên nghiên cứu khoa học
Nguồn: https://uet.edu.vn/example/
## Kế hoạch triển khai hội nghị
| STT | Thời gian | Nội dung |
|---|---|---|
|1|01/02–25/02/2026|Sinh viên đăng ký công trình NCKH, cán bộ hướng dẫn.|
|2|26/02/2026|Viện tập hợp danh sách sinh viên, công trình.|
|3|05/03/2026|Sinh viên nộp báo cáo về Văn phòng Viện.|
|4|09/03/2026|Gửi báo cáo cho phản biện.|
|5|23–27/03/2026|Viện tổ chức Hội nghị SVNCKH cấp Viện.|
Đề nghị sinh viên chủ động liên hệ với các Thầy/Cô để được nhận hướng dẫn và đăng ký tham dự chậm nhất **15/02/2026**.
## Chú ý
1. Nếu nhóm có nhiều sinh viên cùng thực hiện thì trưởng nhóm đại diện đăng ký và liệt kê đầy đủ danh sách nhóm.
## Mâu thuẫn tồn tại trong nguồn
Hai hạn khác nhau.
'''
class DocumentDepth(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name);self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.parent.mkdir(parents=True);self.ledger.write_text('')
  p=self.root/PG;p.parent.mkdir(parents=True);p.write_text(PG_TEXT,encoding='utf8');self.pg=p
 def test_master_and_doctor_separation(self):
  from advisor_public_sections import PINS
  with patch.dict(PINS,{PG:gitblob(self.pg.read_bytes())}):
   r,_=route(self.root,MASTER,{});a=r['answer'];self.assertIn('Bậc 3',a);self.assertIn('hạng tốt nghiệp từ khá',a);self.assertNotIn('Bậc 4',a);self.assertNotIn('4 năm',a)
   r,_=route(self.root,DOCTOR,{});a=r['answer'];self.assertIn('Bậc 4',a);self.assertIn('hạng Giỏi',a);self.assertNotIn('Bậc 3',a)
 def test_pg_hold_and_invalid_scope(self):
  from advisor_public_sections import PINS
  with patch.dict(PINS,{PG:gitblob(self.pg.read_bytes())}):
   for q in (MASTER+' và tiến sĩ',MASTER+' của em',MASTER+' năm 2025',MASTER+' học phí',MASTER+' đủ điều kiện không'):
    self.assertIsNone(route(self.root,q,{}),q)
   self.ledger.write_text(json.dumps({'doc_id':'pg','source_path':PG}));self.assertIsNone(route(self.root,MASTER,{}));self.ledger.write_text('');self.pg.write_text(PG_TEXT+'changed');self.assertIsNone(route(self.root,MASTER,{}))
 def test_research_process_and_conflict(self):
  row=RESEARCH_ARCHIVES[0];path=self.root/'data/raw/uet/source_archives/html_to_md'/row[2];path.parent.mkdir(parents=True);path.write_text(RESEARCH_TEXT,encoding='utf8')
  with patch('advisor_document_overview.RESEARCH_ARCHIVES',((row[0],row[1],row[2],gitblob(path.read_bytes())),)):
   r,_=route(self.root,RESEARCH,{});a=r['answer'];self.assertIn('cán bộ hướng dẫn',a);self.assertIn('nộp báo cáo',a);self.assertIn('trưởng nhóm',a);self.assertIn('hai hạn đăng ký mâu thuẫn',a);self.assertNotIn('15/02/2026',a);self.assertIn('không phải quy định hoặc lịch chung toàn UET',a)
   for q in (RESEARCH+' cấp trường',RESEARCH+' Khoa Điện tử',RESEARCH+' năm 2023',RESEARCH+' mssv 12345678',RESEARCH+' hạn đăng ký'):
    self.assertIsNone(route(self.root,q,{}),q)
   self.ledger.write_text(json.dumps({'doc_id':'held','source_path':path.relative_to(self.root).as_posix()}));self.assertIsNone(route(self.root,RESEARCH,{}))
 def test_explicit_time_plan(self):
  q='Gợi ý một buổi luyện tập thuật toán 75 phút, có cách tự kiểm tra.'
  self.assertEqual(requested_minutes(q),75);self.assertIsNone(requested_minutes('Vì sao thuật toán này chạy 75 phút?'))
  good='- 15 phút: Tự nhớ lại kiến thức nền.\n- 40 phút: Giải hai bài tập và chạy kiểm thử.\n- 20 phút: Ghi lại lỗi và làm lại.'
  self.assertEqual(planned_minutes(good),[15,40,20]);self.assertTrue(validate({'advice':good,'ids':[]},q,[]));self.assertIn('đúng 75 phút',payload(q,'',[])['messages'][1]['content'])
  for bad in (good.replace('40 phút','50 phút'),'Đọc sách và làm bài tập mỗi ngày để hiểu rõ kiến thức. Sau đó tự kiểm tra kết quả.'):
   d={};self.assertIsNone(validate({'advice':bad,'ids':[]},q,[],d));self.assertEqual(d['validation_reason'],'invalid_time_plan')
