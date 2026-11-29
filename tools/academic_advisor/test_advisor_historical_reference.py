"""Product-only historical document access; invented fixture numbers, not UET facts."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from knowledge import Index
from reference_knowledge import ReferenceLibrary
from advisor_structured_corpus import get
from advisor_grounded_answer import collect,still_valid

class HistoricalReference(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
        self.rel='data/raw/uet/markdown/2022/dinh_muc_hoc_phi_2022.md'
        self.p=self.put(self.rel,'# Định mức học phí đại học\n**Điều 1. Mức thu học phí**\nHọc phí đại học theo định mức ban đầu là 1234567 đồng mỗi học kỳ.\n')
        self.row={'doc_id':'fixture-historical','content_sha256':hashlib.sha256(self.p.read_bytes()).hexdigest(),'reason':'historical_hold: original rate subsequently revised','evidence_reference':'https://uet.edu.vn/fixture.pdf'}
        self.ledger=self.put('data/versioning/publication_holds.jsonl','');self.set_holds([self.row]);self.lib=ReferenceLibrary(self.root)
    def put(self,rel,text):
        p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8');return p
    def set_holds(self,rows):self.ledger.write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf8')
    def test_historical_scope_and_research_isolation(self):
        q='Mức thu học phí đại học ban đầu năm học 2022-2023 là bao nhiêu?'
        c=get(self.lib);rows,stats=c.search(self.lib,q)
        self.assertTrue(rows);self.assertTrue(all(r.status=='historical_reference' for r in rows));self.assertIn('1234567',rows[0].text)
        self.assertFalse(c.search(self.lib,'Mức thu học phí đại học hiện tại?')[0]);self.assertFalse(c.search(self.lib,'Học phí đại học năm 2025?')[0])
        self.assertFalse(any(x.path==self.rel for x in Index(self.root).chunks));self.assertFalse(any(x.path==self.rel for x in self.lib.get().chunks))
        self.assertEqual(c.inventory()['access_counts']['historical_reference'],1)
        ps=collect(self.lib,q,{});self.assertTrue(ps);self.assertIn('bản lịch sử',ps[0].title);self.assertTrue(still_valid(self.lib,ps,q))
        self.set_holds([self.row,dict(self.row,reason='quality_hold: corrupt table')]);self.assertFalse(c.search(self.lib,q)[0]);self.assertFalse(still_valid(self.lib,ps,q))
    def test_modified_source_stays_blocked(self):
        c=get(self.lib);self.p.write_text('Mức học phí thay đổi thành 9999999 đồng.',encoding='utf8')
        self.assertFalse(c.search(self.lib,'Mức thu học phí đại học năm 2022?')[0])
    def test_nonhistorical_and_unofficial_holds(self):
        for row in [dict(self.row,reason='catalog_only: personal awards'),dict(self.row,evidence_reference='https://example.com/fixture.pdf'),dict(self.row,reason='quality_hold: malformed'),dict(self.row,content_sha256='a'*64,source_path=self.rel)]:
            self.set_holds([row]);lib=ReferenceLibrary(self.root);self.assertFalse(get(lib).search(lib,'Mức thu học phí đại học năm 2022?')[0])
if __name__=='__main__':unittest.main()
