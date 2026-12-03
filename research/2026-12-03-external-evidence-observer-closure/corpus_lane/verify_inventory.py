#!/usr/bin/env python3
"""Verify source immutability, scope arithmetic, locators and privacy boundaries.

This is an integrity receipt, not validation of the cited science. Run against
the authorized source workspace. No network calls and no source writes occur.
"""
import collections
import datetime
import hashlib
import json
import re
import inventory
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PUBLIC_NAMES = [
    'inventory.py', 'build_review.py', 'verify_inventory.py', 'REPORT.md',
    'SOURCE_COVERAGE.json', 'PUBLIC_CANDIDATE_CATALOG.json',
    'WITHHELD_PRIVATE_LINK_LOCATORS.json', 'NAMED_FAMILY_LOCATORS.json',
    'RECOVERED_HISTORICAL_EXTERNAL_CATALOG.json', 'PRIMARY_SOURCE_REVIEW.json',
    'CORRECTION_CONTINUITY.json', 'UNRESOLVED_HISTORICAL_CANDIDATES.json',
    'REVIEW_QUEUE_STATUS.json',
]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(name):
    return json.loads((OUT/name).read_text())

def nodes(value):
    yield value
    if isinstance(value, dict):
        for item in value.values():
            yield from nodes(item)
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item)

checks = []
def check(label, condition, details=None):
    checks.append({'check':label, 'passed':bool(condition), 'details':details})

coverage = read('SOURCE_COVERAGE.json')
files = coverage['files']
pathmap = {r['path']:r for r in files}
changed = []
for row in files + coverage['excluded_files']:
    path = ROOT/row['path']
    if not path.is_file() or path.stat().st_size != row['bytes'] or sha(path) != row['sha256']:
        changed.append(row['path'])
check('All scanned and excluded original files retain their recorded byte hashes', not changed,
      {'files_checked':len(files)+len(coverage['excluded_files']), 'mismatches':changed})

extraction_errors = []
for row in files:
    if 'extraction_path' in row:
        path = ROOT/row['extraction_path']
        if not path.is_file() or sha(path) != row['extraction_sha256']:
            extraction_errors.append(row['extraction_path'])
check('Extracted text still matches recorded extraction hashes', not extraction_errors,
      {'files_checked':sum('extraction_path' in r for r in files), 'mismatches':extraction_errors})

bad_duplicates = []
for row in coverage['duplicate_files']:
    path = ROOT/row['path']
    target = ROOT/row['identical_to']
    if not path.is_file() or not target.is_file() or sha(path) != row['sha256'] or sha(target) != row['sha256']:
        bad_duplicates.append(row['path'])
check('Every excluded duplicate is byte-identical to its recorded retained alias', not bad_duplicates,
      {'duplicate_files_checked':len(coverage['duplicate_files']), 'mismatches':bad_duplicates})

counts = dict(collections.Counter(r['scope'] for r in files))
expected_counts = {'project_source':23, 'recovered_private_archive_or_catalog':16,
                   'supplemental_cache_or_prior_report':575}
check('Discovery scope arithmetic agrees with the manifest',
      len(files)==614 and counts==coverage['scope_counts']==expected_counts and
      sum(r['bytes'] for r in files)==coverage['original_bytes_scanned']==86998451 and
      sum(r['lines'] for r in files)==coverage['decoded_lines_scanned']==1800896 and
      len(coverage['duplicate_files'])==coverage['deduplicated_file_copies']==438 and
      len(coverage['excluded_files'])==2, counts)

hist = read('RECOVERED_HISTORICAL_EXTERNAL_CATALOG.json')
workbook = read('private/WORKBOOK_ROWS.json')['Catalogue'][1:]
historical_counts = {
    'all_candidates':len(workbook),
    'marked_external':sum(r[1]=='Yes' for r in workbook),
    'marked_research_papers':sum(r[38]=='Yes' for r in workbook),
    'prior_registry_members':sum(r[37]=='Yes' for r in workbook),
    'historical_identity_checks':sum(r[4]=='Yes' for r in workbook),
    'historical_unchecked_external_candidates':sum(r[1]=='Yes' and r[4]!='Yes' for r in workbook),
}
check('Historical catalogue counts recompute from extracted worksheet rows',
      historical_counts==coverage['historical_workbook_counts'] and len(hist)==224,
      historical_counts)

catalogue = read('PUBLIC_CANDIDATE_CATALOG.json')
withheld = read('WITHHELD_PRIVATE_LINK_LOCATORS.json')
check('Identifier totals and classifications reconcile',
      len(catalogue)==coverage['public_candidate_count']==1224 and
      len(withheld)==coverage['private_link_candidate_count']==10 and
      len(catalogue)+len(withheld)==coverage['candidate_identifiers_total']==1234 and
      len({r['id'] for r in catalogue})==len(catalogue) and
      sum(coverage['candidate_classification_counts'].values())==1234,
      {'public_identifiers':len(catalogue), 'withheld_identifiers':len(withheld)})

bad_locators = []
embedded_link_positions = {}
for record in catalogue + withheld:
    for loc in record['occurrences']:
        row = pathmap.get(loc['source'])
        valid_position = False
        if row is not None and isinstance(loc['line'], int):
            valid_position = 1 <= loc['line'] <= row['lines']
        elif row is not None and loc['line'] is None:
            if loc['source'] not in embedded_link_positions:
                path = ROOT/loc['source']
                parser = {'.mht':inventory.mht_text, '.pdf':inventory.pdf_text,
                          '.docx':inventory.docx_text, '.xlsx':inventory.xlsx_text}[path.suffix]
                parsed = parser(path)
                embedded_link_positions[loc['source']] = {(part, rid) for part, rid, _ in parsed[2]}
            valid_position = (loc.get('relationship_part_or_sheet'), loc.get('relationship_id_or_cell')) in embedded_link_positions[loc['source']]
        if row is None or loc['source_sha256'] != row['sha256'] or not valid_position:
            bad_locators.append({'source':loc['source'], 'line':loc['line']})
check('Every candidate locator resolves to a scanned source hash and valid text line or embedded-link position',
      not bad_locators, {'invalid_locators':bad_locators})

public_json = {name:read(name) for name in PUBLIC_NAMES if name.endswith('.json')}
forbidden_fields = {'context','raw_text','archive_text','excerpt','raw_excerpt'}
field_leaks = []
query_leaks = []
private_hosts = {'chatgpt.com','chat.openai.com','docs.google.com','drive.google.com','notebooklm.google.com'}
secret_keys = re.compile(r'^(?:token|sharing_token|access_token|refresh_token|secret|password|signature|sig|api_key|auth)$', re.I)
private_urls = []
for name, value in public_json.items():
    for item in nodes(value):
        if isinstance(item, dict):
            field_leaks.extend({'file':name,'field':key} for key in item if key in forbidden_fields)
        if isinstance(item, str) and item.startswith(('https://','http://')):
            url = urlsplit(item)
            if url.hostname in private_hosts:
                private_urls.append({'file':name,'host':url.hostname})
            for key,_ in parse_qsl(url.query,keep_blank_values=True):
                if secret_keys.fullmatch(key):
                    query_leaks.append({'file':name,'host':url.hostname,'parameter':key})
check('Public JSON excludes raw archive context and selected credential/session URL patterns',
      not field_leaks and not query_leaks and not private_urls,
      {'raw_context_fields':field_leaks,'secret_parameter_names':query_leaks,
       'private_session_hosts':private_urls,
       'limitation':'Schema and URL-pattern inspection does not establish that every metadata string is non-sensitive.'})
check('Withheld private-link ledger contains only digests, classes and locators',
      all(set(r)=={'identifier_sha256','classification','occurrences'} and
          re.fullmatch(r'[0-9a-f]{64}',r['identifier_sha256']) for r in withheld))

reviews = read('PRIMARY_SOURCE_REVIEW.json')['entries']
check('Publication review records have unique IDs/DOIs and explicit bounded read depth',
      len(reviews)==21 and len({r['id'] for r in reviews})==21 and
      len({r['doi'].lower() for r in reviews})==21 and
      all(r['read_depth'] and r['claim_ceiling'] and r['continuity_status'] and
          r['retrieved_web_refs'] and r['is_torus_validation'] is False for r in reviews),
      {'records':len(reviews),'author_datasets_reproduced':0})

queue = read('REVIEW_QUEUE_STATUS.json')['entries']
queue_counts = dict(collections.Counter(r['current_pass_ledger'] or 'not_reviewed' for r in queue))
check('Earlier priority queue now identifies actual current-pass ownership',
      len(queue)==29 and queue_counts=={
          'ROOT_SOURCE_LEDGER.json':3, 'corpus_lane/PRIMARY_SOURCE_REVIEW.json':9,
          'bio_ai_lane/STUDY_LEDGER.json':1, 'not_reviewed':16},
      queue_counts)

receipt = {
    'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope':'File integrity, locator arithmetic, explicit source-review boundaries and public/private separation. Not a replication or scientific validity test.',
    'status':'PASS' if all(r['passed'] for r in checks) else 'FAIL',
    'checks':checks,
    'sources_modified_by_this_verifier':0,
    'network_calls':0,
}
(OUT/'VERIFICATION.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
public_files = PUBLIC_NAMES + ['VERIFICATION.json']
manifest = {'scope':'Allowlist for the public-safe corpus-lane artifact package. Excludes private extracted texts and full private source workbooks/archives.',
            'files':[{'path':n,'bytes':(OUT/n).stat().st_size,'sha256':sha(OUT/n)} for n in public_files]}
(OUT/'PUBLIC_SAFE_FILES.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':receipt['status'],'checks':len(checks),
                  'failed_checks':[r['check'] for r in checks if not r['passed']],
                  'public_files':len(public_files)},indent=2))
raise SystemExit(0 if receipt['status']=='PASS' else 1)
