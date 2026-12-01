import copy, unittest, os
from unittest.mock import patch
from advisor_query_language import normalize,public_variant
from advisor_analysis_tool import validate,execute,route,write_request
from advisor_class_roster import signature
from advisor_roster_entities import unresolved_named
from whatif import simulate
from advisor_grounded_answer import synthesis_payload,Evidence
from advisor_evidence_select import selection_payload
from local_slm import OLLAMA_TAG
from test_advisor_class_roster import fixture

class FinalGeneralization(unittest.TestCase):
    def test_language_preserves_numbers_and_code(self):
        self.assertEqual(normalize('đk tn, 3,65, INT3508, 24020001'), 'điều kiện tốt nghiệp, 3,65, INT3508, 24020001')
        self.assertIn('K70',normalize('AI khóa 70'))
        self.assertEqual(public_variant('mssv 24020001 cpa bn',{}),'mssv 24020001 cpa bn')
        self.assertEqual(public_variant('cntt k69 tổng tc',{'kind':'student'}),'cntt k69 tổng tc')
        self.assertIn('tốt nghiệp',public_variant('đk tn của sv UET K69',{}))
    def test_unknown_name_not_ordinary_sentence(self):
        self.assertFalse(unresolved_named('em vắng buổi thi cuối kỳ vì ốm thì điểm F luôn à'))
        self.assertTrue(unresolved_named('Em Nguyễn Văn Vô Danh học hành thế nào?'))
    def test_aggregate_and_ties(self):
        rows=[{'cpa':3.0},{'cpa':3.0},{'cpa':1.0},{'cpa':None}]
        p={'operation':'median','field':'cpa','conditions':[],'join':'all','show_names':False}
        self.assertTrue(validate(p,'CPA trung vị của lớp, không phải trung bình'))
        self.assertEqual(execute(p,rows)[0],3.0);self.assertEqual(execute(p,rows)[2],1)
        p.update(operation='max',show_names=True)
        self.assertEqual(len(execute(p,rows)[1]),2)
        self.assertFalse(validate(p,'CPA trung vị của lớp'))
    def test_condition_and_missing(self):
        p={'operation':'list','field':'none','conditions':[{'field':'gpa_semester','op':'lt','value':2.0},{'field':'owed_credits','op':'gt','value':0}], 'join':'all','show_names':True}
        q='Lọc sinh viên trong lớp có GPA dưới 2 và nợ môn'
        self.assertTrue(validate(p,q))
        rows=[{'gpa_semester':1.8,'owed_credits':4},{'gpa_semester':1.7,'owed_credits':None},{'gpa_semester':3.0,'owed_credits':None},{'gpa_semester':1.5,'owed_credits':0}]
        self.assertEqual(execute(p,rows),(1,[rows[0]],1,1))
        bad=copy.deepcopy(p);bad['conditions'][0]['value']=3;self.assertFalse(validate(bad,q))
        bad=copy.deepcopy(p);bad['conditions'][0]['op']='gt';self.assertFalse(validate(bad,q))
        bad=copy.deepcopy(p);bad['conditions'].pop();self.assertFalse(validate(bad,q))
    def test_read_only_and_no_scope_leak(self):
        r=fixture();before=copy.deepcopy(r)
        found=route('CPA trung vị của lớp, không phải trung bình',{},None,r,planner=lambda _: self.fail('no model needed'))
        self.assertIsNotNone(found);self.assertEqual(r,before);self.assertEqual(found[1]['scope'],signature(r))
        for q in ('CPA trung vị của lớp K70','CPA trung vị toàn trường','GPA của 24020001','Tính học phí lớp tôi'):
            self.assertIsNone(route(q,{},None,r,planner=lambda _: self.fail('unsafe scope')))
        self.assertTrue(write_request('Hãy cập nhật điểm GPA trong hồ sơ thành 4.0',None,r,{}))
        self.assertFalse(write_request('Giả sử GPA của em tăng lên 4',None,r,{}))
    def test_calculator_general_grammar(self):
        a=simulate('CPA 2.4 đã tích lũy 75 tc, kỳ tới 15 tc GPA 3.6 thì CPA mới bao nhiêu?')
        self.assertEqual(a['projected_cpa'],'2.6')
        a=simulate('50 tc CPA 3,1 thêm 10 tc GPA 2,5 thì CPA còn bn')
        self.assertEqual(a['projected_cpa'],'3.0')
        self.assertIsNone(simulate('CPA 2.4 đã tích lũy 75 tc, kỳ tới 15 tc GPA 3.6 thì CPA mới đủ điều kiện học bổng không?'))
    def test_model_selection_is_local_and_pinned(self):
        p=Evidence('Điều 1','Nội dung có căn cứ để đối chiếu.','test.md','a'*64,None,'archived_reference')
        with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':'qwen3.5:4b-q4_K_M'}):
            self.assertEqual(synthesis_payload('Quy định?', [p])['model'],OLLAMA_TAG)
            self.assertEqual(selection_payload('Quy định?', [(p,p.text)])['model'],OLLAMA_TAG)
            from advisor_knowledge_use import advice_model
            self.assertEqual(advice_model(),'qwen3.5:4b-q4_K_M')
        with patch.dict(os.environ,{'CHRONOREG_ADVICE_MODEL':'https://untrusted.invalid'}):
            self.assertEqual(synthesis_payload('Quy định?', [p])['model'],OLLAMA_TAG)
if __name__=='__main__':unittest.main()
