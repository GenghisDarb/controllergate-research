"""Audit metadata only: reconcile source ledgers without changing lane results.

Uses exact normalized identifiers, explicit historical IDs and four exact
archive-line associations. It does not infer scientific validity from counts.
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import urlparse, unquote
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent

INPUTS = {
    'corpus': ('corpus_lane/PRIMARY_SOURCE_REVIEW.json', 'entries'),
    'physics': ('physics_sources_lane/PHYSICS_SOURCE_LEDGER.json', 'records'),
    'biology_ai': ('bio_ai_lane/STUDY_LEDGER.json', 'entries'),
    'root': ('ROOT_SOURCE_LEDGER.json', 'records'),
}
DEPTH_LEGEND = {
    'S': 'Selected substantive scientific methods, results or derivation sections read; or substantive official model documentation. Not a claim of every page, proof or supplement read.',
    'L': 'Limited selected primary passages or indexed excerpts beyond the abstract; incomplete direct methods/full-text access.',
    'A': 'Primary abstract and identity, possibly introduction, data statements or opening pages; not a methods audit.',
    'M': 'Identity, reference trail or release metadata only; not a scientific-content audit.',
}
CORPUS_DEPTH = {
    'E01':'M', 'E01a':'M', 'E01b':'A', 'E02':'A', 'E03':'S',
    'E04':'A', 'E05':'L', 'E06':'A', 'E07':'A', 'E08':'A',
    'E09':'S', 'E10':'S', 'E11':'A', 'E12':'A', 'E13':'L',
    'E14':'A', 'E15':'A', 'E16':'A', 'E17':'A', 'E18':'S', 'E19':'S',
}
BIO_DEPTH = {
    'BIO01':'S', 'BIO02':'S', 'BIO03':'L', 'BIO04':'A',
    'BIO05':'L', 'BIO06':'A', 'BIO07':'A', 'BIO08':'A',
    'BIO09':'A', 'BIO10':'L', 'BIO11':'L', 'BIO12':'S',
    'BIO13':'L', 'BIO14':'S', 'BIO15':'A', 'BIO16':'A',
    'AI01':'S', 'AI02':'S', 'METHOD01':'A', 'METHOD02':'A',
    'GCP01':'A', 'GCP02':'A', 'EXTRA01':'A', 'EXTRA02':'A',
    'EXTRA03':'A', 'EXTRA04':'A',
}

def read(relative):
    return json.loads((HERE / relative).read_text())

def sha(relative):
    return hashlib.sha256((HERE / relative).read_bytes()).hexdigest()

def normalize_doi(value):
    value = unquote(str(value or '')).strip().lower()
    return re.sub(r'^https?://(?:dx\.)?doi\.org/', '', value)

def normalize_url(value):
    value = str(value or '').strip()
    if not value:
        return ''
    u = urlparse(value)
    host = u.netloc.lower().removeprefix('www.')
    path = unquote(u.path).rstrip('/')
    if host == 'arxiv.org':
        arxiv = re.search(r'/(?:html|pdf|abs)/(.+?)(?:v\d+)?(?:\.pdf)?$', path)
        if arxiv:
            return 'arxiv:' + arxiv.group(1).lower()
    return host + path

def historical_ids(value):
    result = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {'catalog_id','catalogue_id','historical_catalogue_id','historical_catalogue_ids'}:
                result.extend(item if isinstance(item, list) else [item])
            else:
                result.extend(historical_ids(item))
    elif isinstance(value, list):
        for item in value:
            result.extend(historical_ids(item))
    return [item for item in result if item]

raw = []
input_hashes = {}
original_records = {}
for lane, (relative, key) in INPUTS.items():
    document = read(relative)
    input_hashes[relative] = sha(relative)
    for row in document[key]:
        rid = lane + ':' + row['id']
        original_records[rid] = row
        doi = normalize_doi(row.get('doi'))
        url = normalize_url(row.get('primary_url'))
        original_depth = row.get('read_depth', row.get('verification_depth'))
        depth = (CORPUS_DEPTH[row['id']] if lane == 'corpus' else
                 BIO_DEPTH[row['id']] if lane == 'biology_ai' else original_depth)
        kind = 'article_or_preprint'
        if rid == 'corpus:E01':
            kind = 'commentary'
        elif rid == 'physics:P26':
            kind = 'data_release'
        elif rid == 'biology_ai:BIO12':
            kind = 'official_documentation_family'
        identity = ('doi:' + doi) if doi else ('url:' + url)
        assert identity not in {'url:', 'doi:'}
        raw.append({
            'record_id': rid, 'lane': lane, 'input': relative,
            'title': row['title'], 'doi': doi or None,
            'primary_url': row.get('primary_url'),
            'normalized_primary_url': url,
            'identity_key': identity, 'source_kind': kind,
            'normalized_read_depth': depth, 'original_read_depth': original_depth,
            'historical_catalogue_ids': sorted(set(historical_ids(row))),
        })

# A different DOI is not merged by a loose title resemblance. An exact shared
# canonical URL could expose a publication/preprint duplicate for manual review.
groups = defaultdict(list)
url_groups = defaultdict(list)
for row in raw:
    groups[row['identity_key']].append(row)
    url_groups[row['normalized_primary_url']].append(row)
possible_aliases = [
    {'url': url, 'record_ids': [r['record_id'] for r in rows]}
    for url, rows in url_groups.items()
    if len({r['identity_key'] for r in rows}) > 1
]
assert not possible_aliases, 'Review shared-URL/different-DOI records before counting.'
duplicates = [
    {'identity_key': identity, 'members': [r['record_id'] for r in rows]}
    for identity, rows in groups.items() if len(rows) > 1
]
rank = {'M':0, 'A':1, 'L':2, 'S':3}
unique = []
for identity, rows in groups.items():
    preferred = max(rows, key=lambda r: rank[r['normalized_read_depth']])
    unique.append({**preferred, 'members': [r['record_id'] for r in rows]})

# These four titleless press entries are linked by exact source file and line,
# not by a fuzzy inference from a popular-science headline.
archive_matches = {
    'AX6d05cb0d5b': ('biology_ai:EXTRA01',13516),
    'AX3bdf05a092': ('biology_ai:EXTRA02',3618),
    'AX34c4419fe7': ('biology_ai:EXTRA03',13875),
    'AXa83dafff63': ('biology_ai:EXTRA04',13888),
}

def reconcile_queue(relative, key=None):
    document = read(relative)
    rows = document[key] if key else document
    matched = []
    unmatched = []
    for row in rows:
        hid = row['historical_catalogue_id']
        doi = normalize_doi(row.get('doi'))
        url = normalize_url(row.get('primary_url'))
        hits = []
        for r in raw:
            methods = []
            if hid in r['historical_catalogue_ids']:
                methods.append('explicit_historical_catalogue_id')
            if doi and doi == r['doi']:
                methods.append('exact_normalized_doi')
            if url and url == r['normalized_primary_url']:
                methods.append('exact_normalized_primary_url')
            if hid in archive_matches and r['record_id'] == archive_matches[hid][0]:
                old = row['original_source_locator']
                new = original_records[r['record_id']]['origin']
                assert old['source'] == new['source_file']
                assert old['line_start'] == new['line'] == archive_matches[hid][1]
                methods.append('exact_original_archive_source_and_line')
            if methods:
                hits.append({'record_id':r['record_id'],'matching_methods':methods})
        out = {
            'historical_catalogue_id':hid,
            'historical_workbook_row':row.get('historical_workbook_row'),
            'title':row.get('title'), 'doi':row.get('doi'),
            'primary_url':row.get('primary_url'),
        }
        if hits:
            matched.append({**out, 'current_matches':hits})
        else:
            unmatched.append(out)
    return {
        'input':relative, 'input_sha256':sha(relative),
        'input_rows':len(rows),'matched_to_current_ledger_rows':len(matched),
        'not_reconciled_to_current_ledgers':len(unmatched),
        'interpretation':'Remaining rows are not automatically valid distinct external papers or never previously reviewed. This is a conservative join against the four present ledgers, not a new full identity audit.',
        'matched':matched,'not_reconciled':unmatched,
    }

physics = read(INPUTS['physics'][0])
support = []
for i, row in enumerate(physics['supporting_primary_records'], 1):
    support.append({
        'id':f'physics:support{i}', **row, 'normalized_read_depth':'M',
        'relation_to_main_records':('metadata_about_existing_main_work' if i == 4 else 'additional_official_documentation'),
        'main_work_record_id':('physics:P31' if i == 4 else None),
        'counts_as_additional_research_paper':False,
    })

coverage = read('corpus_lane/SOURCE_COVERAGE.json')
coverage_keys = ['project_sources_scanned','supplemental_unique_sources_scanned',
                'original_bytes_scanned','decoded_lines_scanned',
                'candidate_identifiers_total','public_candidate_count',
                'private_link_candidate_count','deduplicated_file_copies',
                'recovered_archive_or_catalog_sources_scanned']

critique = [
    {
        'id':'C01','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'No contradiction between the biology lane failing lossy material projections and the root lane constructing exact hidden-state lifts.',
        'reason':'They use different generators and maps. Strong lumpability is conditional: some hidden states can be discarded exactly, while hidden catalyst context in the declared model cannot.',
        'required_interpretation':'Neither all coarse views are sufficient nor all coarse views are invalid.',
    },
    {
        'id':'C02','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'Fourteen measured phases, fourteen hidden states and fourteen TLD functional roles are different quantities.',
        'reason':'The 15/28-state lifts refute identification of hidden state count from that readout; they are not new executions of notebook 25 or a comparison of fully specified 14/15-role TLD theories.',
        'required_interpretation':'Do not present the lifts as overturning the original notebook result or proving every 15-layer architecture survives.',
    },
    {
        'id':'C03','severity':'material_scope_guard','status':'metadata_corrected_by_request',
        'finding':'Harmonic covariance aliases are supplemental exploratory analysis.',
        'reason':'They were not explicit in the original observer-inference frozen design. The independent checker now distinguishes 1438 predeclared numerical comparisons from 52 exploratory comparisons.',
        'required_interpretation':'Exact later verification does not retroactively turn exploration into a prospective confirmatory analysis. Covariance equality is weaker than whole path-law equality.',
    },
    {
        'id':'C04','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'Primary-source identity, abstract checking, substantive reading, synthetic verification and empirical replication must remain separate.',
        'reason':'Most current records are not full methods reviews. No external raw-data experiment was independently replicated by these lanes.',
        'required_interpretation':f'Do not say all {len(unique)} records are papers exhaustively read or independently validate TORUS. Counts measure documented review coverage, not strength of confirmation.',
    },
    {
        'id':'C05','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'New calculations are model-specific certificates or applications of established mathematics.',
        'reason':'Lumpability, rate/time reparametrization, phase/delay ambiguity, finite-aperture charge and thermodynamic bounds have established foundations.',
        'required_interpretation':'Their combination is a substantive technical benchmark; a major original discovery or publishable predictive advantage still needs separate novelty and external validation.',
    },
    {
        'id':'C06','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'Biological activity context is source-grounded; the present kinetic choices and catalyst switching are illustrative.',
        'reason':'Reactome and the CTLH experiment distinguish molecular presence from activity. They do not determine the benchmark rates or assign the three assertions to the TLD shell.',
        'required_interpretation':'Retain the functional interpretation without promoting arbitrary parameter choices or coordinate-reduction counts into biological measurements.',
    },
    {
        'id':'C07','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'Follow-up papers and correction trails change which evidence is current.',
        'reason':'GWTC-5 is not a new echo search; the later GCP interpretation is not confirmation of global consciousness; RLM v3 adds task-dependent depth results; several old project corrections were already made.',
        'required_interpretation':'Credit repaired history, distinguish new rechecks from new corrections, and retain adverse or limited later results.',
    },
    {
        'id':'C08','severity':'material_scope_guard','status':'preserved_in_reports',
        'finding':'An observation-qualified certificate is not automatically the original TLD closure predicate.',
        'reason':'Markov sufficiency, global topological degree, finite-aperture charge and resource restoration test different properties.',
        'required_interpretation':'These examples support explicit observation maps; they do not excuse an arbitrary post-result change of closure definition or guarantee a repair of every historical closure failure.',
    },
]

reports = [
    'corpus_lane/REPORT.md', 'physics_sources_lane/PHYSICS_REPORT.md',
    'bio_ai_lane/REPORT.md', 'observer_inference_lane/FROZEN_DESIGN.json',
    'bio_ai_lane/ROOT_OBSERVER_VERIFICATION.json',
]
result = {
    'schema':'torus-pass4-integration-audit-v1',
    'created_utc':datetime.now(timezone.utc).isoformat(),
    'scope':'Deduplicated accounting and interpretation review of four present ledgers. No new broad literature search or external experiment replication. Lane scientific results are unchanged.',
    'input_ledgers_sha256':input_hashes,
    'reports_and_specs_inspected_sha256':{p:sha(p) for p in reports},
    'counts':{
        'main_ledger_record_entries':len(raw),
        'main_records_by_lane':dict(Counter(r['lane'] for r in raw)),
        'deduplicated_main_works_or_source_families':len(unique),
        'duplicate_main_record_groups':len(duplicates),
        'source_kinds':dict(Counter(r['source_kind'] for r in unique)),
        'reading_depth_main_records':dict(Counter(r['normalized_read_depth'] for r in unique)),
        'reading_depth_article_or_preprint_records':dict(Counter(r['normalized_read_depth'] for r in unique if r['source_kind']=='article_or_preprint')),
        'supporting_document_records':len(support),
        'supporting_documents_about_an_existing_main_work':1,
        'additional_official_documentation_records':3,
        'record_entries_including_supporting_documents':len(raw)+len(support),
        'independent_external_experiments_replicated_here':0,
        'independent_supporting_experiment_count':'Not computed; neither unique DOIs nor source families establish experimental independence.',
    },
    'reading_depth_legend':DEPTH_LEGEND,
    'reading_depth_normalization_note':'Original qualitative descriptions are retained. Corpus and biology records are conservatively normalized here; S never means every page or proof read. A figure caption or data statement alone is not a methods audit. Article/preprint includes theory, methods, conceptual and review papers, not only empirical studies.',
    'deduplication_rules':[
        'Case-insensitive normalized DOI is the preferred identity key; otherwise canonical primary URL.',
        'Canonical arXiv URLs ignore abs/html/pdf wrappers and version suffixes when checking aliases.',
        'Different papers in the same family remain different records; conceptual or experimental independence is not inferred.',
        'Exact shared-URL/different-DOI cases require explicit review before counting. None occurs in the current input.',
        'Reactome documentation plus two reaction records are one official-documentation family, not an additional research paper.',
        'The Talbot institutional publication page is supporting metadata for physics:P31, not another scientific study.',
    ],
    'duplicate_main_groups':duplicates,
    'possible_unresolved_identity_aliases':possible_aliases,
    'main_source_records':unique,
    'supporting_documents':support,
    'automated_inventory_counts_not_papers_read':{k:coverage.get(k) for k in coverage_keys},
    'historical_unchecked_queue_reconciliation':reconcile_queue('corpus_lane/UNRESOLVED_HISTORICAL_CANDIDATES.json','entries'),
    'unassigned_primary_queue_reconciliation':reconcile_queue('corpus_lane/REVIEW_QUEUE_STATUS.json','entries'),
    'explicit_unresolved_scope':[
        'This pass does not establish access to every past chat, video, absent attachment or private source. Automated scans are broader than the human-level primary reviews.',
        'Unchecked historical queue entries can be duplicated, malformed, internal, nonpaper or already addressed elsewhere. Remaining counts mean not joined to these four current ledgers.',
        'The intended Majorana source remains unidentified; the supplied arXiv 2504.12373 lead resolves to universal work extraction. Correcting that identifier does not recover the missing Majorana paper.',
        'No independently usable anomalous 1/14 Talbot dataset or complete current kagome supplementary D6 mapping is established here.',
        'Full raw-data replications, comprehensive retraction/correction searches for every paper, and full proof audits were not performed.',
        'No complete family audit of all time-crystal, anti-time, CMB-alignment, holography, cosmological-structure or three-body references is asserted.',
        'ControllerGate historical R0-R3 progress is recovered; R4 causal planning gain, R5 generalization and R6 prospective validation are not established by the archived material audited here.',
        'A unique physical N14 selection, universal N15 rejection, constant ordering, biological shell assignment, and an empirical TORUS-specific cosmological prediction remain unproved by these outside studies.',
    ],
    'material_report_conflicts_detected':[],
    'critique':critique,
    'review_ceiling':'No material mathematical conflict was found between the inspected lane reports at their stated scope. This is not an independent reproduction of all underlying experiments or a guarantee against unreviewed source errors.',
    'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
(HERE/'INTEGRATION_REVIEW.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(result['counts'],indent=2))
print('Historical unmatched:', result['historical_unchecked_queue_reconciliation']['not_reconciled_to_current_ledgers'])
print('Unassigned unmatched:', result['unassigned_primary_queue_reconciliation']['not_reconciled_to_current_ledgers'])
