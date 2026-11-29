"""Advisor-only, hash-pinned curriculum snapshots. Never changes the research catalog.
Source table transcribed from the supplied HTML; index link scope checked before inclusion.
"""
from pathlib import Path
import hashlib
RECORDS = [{'cohort_from': 2025,
  'cohort_to': None,
  'collection': 'official_uet_extractions',
  'content_html_sha256': '4180c93b710125bd82e74702c390adc6b771ee91786f853165a0d3805770eee2',
  'content_kind': 'curriculum',
  'content_path': 'tools/academic_advisor/supplement_curriculum_httt_QH-2025-plus.md',
  'content_sha256': 'f70124eef50cf592dd75d750b2f219e822ab01eb12a480dd6d66b3c6d1493579',
  'doc_id': 'advisor-curriculum-httt-QH-2025-plus',
  'edition': 'QH-2025-plus (Advisor snapshot)',
  'index_html_sha256': 'e0f6a1d51cee07fe7d09bdad1763ed524520fc22f1eeb9d2b953b462d8cda800',
  'index_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-thong-thong-tin-4-2/',
  'numbered_source_rows': 55,
  'program_identifier': 'httt',
  'reported_total_credits': 135,
  'retrieval_eligible': False,
  'review_status': 'advisor_reference_snapshot_only',
  'source_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-thong-thong-tin-30/'},
 {'cohort_from': 2025,
  'cohort_to': None,
  'collection': 'official_uet_extractions',
  'content_html_sha256': '0d1ade36ff305d6ca418d5712404adfa732dbb14cb715824817be28a491963ce',
  'content_kind': 'curriculum',
  'content_path': 'tools/academic_advisor/supplement_curriculum_khmt_QH-2025-plus.md',
  'content_sha256': 'c168ede4949bcbc856e08ab759a2aba523246b50bb839048fe120670ee678b43',
  'doc_id': 'advisor-curriculum-khmt-QH-2025-plus',
  'edition': 'QH-2025-plus (Advisor snapshot)',
  'index_html_sha256': '7b3e5d678619b6c1415be978a4505080d648f74b9997731d8962c43ed3c3852f',
  'index_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-khoa-hoc-may-tinh-4-2/',
  'numbered_source_rows': 66,
  'program_identifier': 'khmt',
  'reported_total_credits': 135,
  'retrieval_eligible': False,
  'review_status': 'advisor_reference_snapshot_only',
  'source_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-khoa-hoc-may-tinh-30/'},
 {'cohort_from': 2025,
  'cohort_to': None,
  'collection': 'official_uet_extractions',
  'content_html_sha256': '9f88e3cd689d53f58acc649c55eabace696308cf060f3711b1859ecf6eadce35',
  'content_kind': 'curriculum',
  'content_path': 'tools/academic_advisor/supplement_curriculum_ktmt_QH-2025-plus.md',
  'content_sha256': '08949ab4a9c69bd299e138c26e02b4e0a469f91206d148efbe92aac6eccf5774',
  'doc_id': 'advisor-curriculum-ktmt-QH-2025-plus',
  'edition': 'QH-2025-plus (Advisor snapshot)',
  'index_html_sha256': 'b040535a37d6bd8b1b42448b9fe2e7144ac25c6172df6a65ecf3825fc03a27e2',
  'index_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-ky-thuat-may-tinh-4/',
  'numbered_source_rows': 72,
  'program_identifier': 'ktmt',
  'reported_total_credits': 150,
  'retrieval_eligible': False,
  'review_status': 'advisor_reference_snapshot_only',
  'source_url': 'https://uet.edu.vn/chuong-trinh-dao-tao-nganh-ky-thuat-may-tinh-13/'}]

def records(root):
    # The application ships these files together with its release manifest. Empty
    # fixture repositories intentionally have none. Missing or modified files in
    # an actual installation remain registered, so a caller cannot silently fall
    # back to a previous cohort as if the newer snapshot did not exist.
    root=Path(root)
    if not any((root/r['content_path']).exists() for r in RECORDS):return []
    return [dict(r) for r in RECORDS]

def fingerprint(root):
    root=Path(root);out=[]
    for r in records(root):
        p=root/r['content_path']
        try:out.append(hashlib.sha256(p.read_bytes()).hexdigest())
        except OSError:out.append('missing')
    return '|'.join(out).encode('ascii')

def extend_index(index):
    from knowledge import Chunk,split_text
    from advisor_public_sections import read_source
    for r in records(index.root):
        rel=r['content_path']
        try:
            body,sha=read_source(index.root,rel,r['content_sha256'],r['doc_id'])
        except (OSError,ValueError,UnicodeError,KeyError,TypeError):
            index.errors.append(rel+': supplemental source unavailable or changed');continue
        index.inventory.append(dict(path=rel,status='review_pending',sha256=sha))
        title=body.splitlines()[0].strip('# ')
        for heading,chunk in split_text(body):
            if len(chunk.strip())>=20:
                index.chunks.append(Chunk(rel,sha,chunk,' — '.join(dict.fromkeys(x for x in (title,heading) if x)),'review_pending',(2025,),r['doc_id'],r['source_url'],2025,None))
    return index
