"""Integration checks against the actual user-supplied source extracts (not mock rows)."""
import tempfile,unittest,hashlib,json,shutil
from pathlib import Path
from unittest.mock import patch
import advisor_curriculum_supplement as s
import advisor_course_reference as course
import advisor_curriculum_overview as overview
from reference_knowledge import ReferenceLibrary
from advisor_structured_corpus import get
from knowledge import Index

class SupplementalCurricula(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        (self.root/'data/versioning').mkdir(parents=True)
        self.ledger=self.root/'data/versioning/publication_holds.jsonl';self.ledger.write_text('',encoding='utf8')
        self.base=self.root/course.CATALOG;self.base.parent.mkdir(parents=True);self.base.write_text('{"records":[]}',encoding='utf8')
        self.pin=patch.object(course,'PIN',hashlib.sha256(self.base.read_bytes()).hexdigest());self.pin.start();self.addCleanup(self.pin.stop)
        for r in s.RECORDS:
            p=self.root/r['content_path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Path(__file__).resolve().parent/p.name,p)
    def test_catalog_no_research_mutation(self):
        self.assertEqual(len(course.catalog(self.root)['records']),3)
        self.assertEqual(json.loads(self.base.read_text())['records'],[])
        self.assertEqual(Index(self.root).chunks,[])
        self.assertEqual(Index(self.root,include_pending=True).chunks,[])
    def test_every_source_row_and_totals(self):
        for r in s.RECORDS:
            t,h=course.read_source(self.root,r['content_path'],r['content_sha256'],r['doc_id']);self.assertTrue(h)
            self.assertEqual([v for kind,_,v in overview.summary(t) if kind=='total'],[r['reported_total_credits']])
            rows=overview.grouped_rows(t,True);self.assertEqual(len(rows),r['numbered_source_rows'])
            self.assertEqual(len([v for _,v in rows if not v['code']]),4)
            self.assertTrue(any('Khối thay thế' in g for g,_ in rows));self.assertTrue(any('Kỹ năng bổ trợ' in v['name_excerpt'] for _,v in rows))
            self.assertTrue(any(x['prerequisite_status']=='LITERAL_CODES' for x in course.read_rows(t,True)))
    def test_overviews_exact_cohort(self):
        for name,r in zip(('Hệ thống thông tin','Khoa học máy tính','Kỹ thuật máy tính'),s.RECORDS):
            for suffix in (' học những gì?',' khóa QH-2025 học những gì?',' khóa QH-2026 học những gì?'):
                out=overview.render(self.root,'Ngành '+name+suffix)[0];self.assertIn(str(r['reported_total_credits']),out['answer']);self.assertEqual(out['metadata']['source_path'],r['content_path'])
            self.assertIsNone(overview.render(self.root,'Nội dung CTĐT ngành '+name+' khóa K69'))
    def test_course_lookup_and_blank_prereq(self):
        q='Theo CTĐT ngành Hệ thống thông tin khóa QH-2025 học phần UET.IS2099 có bao nhiêu tín chỉ?'
        r=course.lookup(self.root,q)[0];self.assertIn('3 tín chỉ',r['answer']);self.assertIn(s.RECORDS[0]['content_path'],r['metadata']['source_path'])
        self.assertIn('PHI1006',course.relation_lookup(self.root,'Theo CTĐT ngành Khoa học máy tính khóa QH-2025 học phần PEC1008 có học phần tiên quyết là gì?')[0]['answer'])
    def test_public_index_and_scope(self):
        lib=ReferenceLibrary(self.root);ix=lib.get();self.assertTrue(all(x.status=='review_pending' for x in ix.chunks));self.assertTrue(ix.chunks)
        corpus=get(lib);rows,stats=corpus.search(lib,'CTĐT ngành Hệ thống thông tin khóa QH-2025 học phần UET.IS2099 bao nhiêu tín chỉ?');self.assertTrue(rows);self.assertTrue(all(x.path==s.RECORDS[0]['content_path'] for x in rows))
        rows,_=corpus.search(lib,'CTĐT ngành Hệ thống thông tin khóa QH-2024 học phần UET.IS2099 bao nhiêu tín chỉ?');self.assertFalse(rows)
    def test_tampered_or_held(self):
        rec=s.RECORDS[0];q='Ngành Hệ thống thông tin học những gì?';lib=ReferenceLibrary(self.root);lib.get()
        self.ledger.write_text(json.dumps({'doc_id':rec['doc_id'],'content_sha256':rec['content_sha256']})+'\n',encoding='utf8');self.assertIsNone(overview.render(self.root,q));rows,_=get(lib).search(lib,'CTĐT ngành Hệ thống thông tin khóa QH-2025 học phần UET.IS2099 bao nhiêu tín chỉ?');self.assertFalse(rows)
        self.ledger.write_text('',encoding='utf8');(self.root/rec['content_path']).write_text('changed',encoding='utf8');self.assertIsNone(overview.render(self.root,q));self.assertFalse(any(c.path==rec['content_path'] for c in lib.get().chunks))
    def test_pinned_advice_scope(self):
        from advisor_knowledge_use import pinned_answer
        out=overview.render(self.root,'Ngành Hệ thống thông tin học những gì?')[0]
        self.assertTrue(pinned_answer(self.root,out))
        r=s.RECORDS[0];self.ledger.write_text(json.dumps({'doc_id':r['doc_id'],'content_sha256':r['content_html_sha256']})+'\n',encoding='utf8')
        self.assertIsNone(pinned_answer(self.root,out))
