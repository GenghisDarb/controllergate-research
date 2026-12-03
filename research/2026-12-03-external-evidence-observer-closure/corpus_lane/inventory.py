#!/usr/bin/env python3
"""Reproducible discovery scan; classifications are candidates, not validation.

Private extraction/contexts stay below private/. Public ledgers contain locators,
hashes and public references only. Run from the workspace or pass --root PATH.
"""
from __future__ import annotations
import argparse, collections, datetime, hashlib, json, re, urllib.parse, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SUFFIXES={'.txt','.tex','.md','.json','.ipynb','.py','.mht','.html'}
URL_RE=re.compile(r'https?://[^\s<>\[\]{}"`\\]+',re.I)
DOI_RE=re.compile(r'(?<![\w.])(10\.\d{4,9}/[-._;()/:A-Z0-9]+)',re.I)
ARXIV_RE=re.compile(r'(?:(?:arxiv\s*:?\s*)|(?:arxiv\.org/(?:abs|pdf|html)/))((?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?)',re.I)
FAMILIES={
 'boltzmann_memory':r'Boltzmann.{0,30}(?:brain|memor)|Disentangling Boltzmann',
 'recursive_ai':r'recursive language model|hierarchical reasoning model|(?:MIT|Massachusetts).{0,100}(?:recurs|language|LLM)|(?:recurs|language|LLM).{0,100}\bMIT\b|liquid neural|liquid time.constant|nested learning|looped transformer|adaptive comput(?:ation|e)',
 'brain_topology':r'Blue Brain|cliques of neurons|Markram|Reimann|eleven.dimension|11.dimension|simplicial|neural manifolds|persistent homology',
 'metal_snowflakes':r'snowflake|snow.?crystal|Quinquangula|abm2731|202506539',
 'second_sound':r'second sound|thermography.{0,70}superfluid|adg3430',
 'temporal_optics':r'time.?slit|time.?interface|temporal reflection|temporal double|time refraction|Talbot|epsilon.near.zero|\bENZ\b|indium.tin.oxide|4\.4\s*(?:fs|femto)|temporal diffraction',
 'topological_optics':r'exciton.polariton|non.Hermitian|twistronics|supertopolog|moir[eé]|orbital seebeck|chiral phonon',
 'gravity_cosmology':r'NANOGrav|pulsar.timing|gravitational.wave.background|GW150914|echo(?:es)?.{0,45}(?:black.hole|gravitat)|(?:black.hole|gravitat).{0,45}echo|CMB|cosmic.microwave|CCC\+TL|nucleosynthesis|tired.light|cosmological.constant',
 'measurement_gravity':r'measurement.{0,80}black.hole|observ(?:er|ation|ing).{0,80}black.hole|Bekenstein|covariant.entropy|Bousso|Landauer|Salecker|Wigner|quantum.Zeno|quantum.Darwinism|holographic',
 'fractals_learning':r'fractal.basin|limits to predictability|reproducibility in deep learning|basin.geometry',
 'quantum_geometry':r'emergent.topological.semimetal|quasiparticle|quantum.critical|CeRu4Sn6|quantum.ice|quantum.scar|time.crystal|quasicrystal',
 'electron_imaging':r'charge.pair.imaging|valence.electron|ultrafast.electron|hydrogen.dynamics',
 'fluid_pinball':r'fluidic.pinball|fluid.pinball|PIV.array|particle.image.velocimetry|Deng.{0,50}(?:2020|pinball)',
 'reaction_networks':r'Reactome|Petri.net|stoichiometr|chemical.reaction.network|\bCRNT\b|deficiency.zero|kinetic.proofreading|biochemical.oscillat|KaiABC|circadian|metabolic.network|cell.signaling|Milo.{0,50}motif|network.motif',
 'information_control':r'non.commut|commutat|thermodynamic.uncertainty|transfer.entropy|causal.emergence|integrated.information|Markov.blanket|free.energy.principle|non.markov|data.processing.inequal|predictive.information|information.bottleneck|partial.observ',
 'bicycle':r'bicycle|Meijaard|Schwab|gyroscopic',
 'three_body':r'three.body|three.body|figure.eight|Šuvakov|Suvakov|Dmitrašinović|Dmitrasinovic|Moeckel|Chenciner|Montgomery',
 'trust_reproducibility':r'reproducibility.tenets|workflow.provenance|FAIR.princip|W3C.PROV|RO.Crate|Bellinger|Minesweeper',
 'unidentified_archived_claims':r'PRX.{0,15}15.{0,10}021012|5\.6\s*Hz|TIFF|membrane.{0,40}spiral|Tan.{0,25}peak|arrow.of.time',
}
COMPILED={k:re.compile(v,re.I) for k,v in FAMILIES.items()}
NEWS_HOSTS={'phys.org','sciencealert.com','scitechdaily.com','newscientist.com','space.com','livescience.com','quanta','quantamagazine.org','venturebeat.com','indiandefencereview.com','iflscience.com','sciencedaily.com','interestingengineering.com','popularmechanics.com','futurism.com','thebrighterside.news','euronews.com','wired.com','forbes.com','medium.com','researchgate.net','reddit.com','youtube.com','youtu.be','instagram.com','x.com','twitter.com'}
PRIMARY_HOSTS={'arxiv.org','doi.org','dx.doi.org','nature.com','science.org','sciencemag.org','journals.aps.org','link.aps.org','link.springer.com','springer.com','iopscience.iop.org','onlinelibrary.wiley.com','pubmed.ncbi.nlm.nih.gov','pmc.ncbi.nlm.nih.gov','frontiersin.org','mdpi.com','sciencedirect.com','cell.com','pnas.org','royalsocietypublishing.org','academic.oup.com','openreview.net','proceedings.neurips.cc','proceedings.mlr.press','jmlr.org','reactome.org','ajsonline.org','aanda.org','authors.library.caltech.edu','aclanthology.org'}
TRACKING_PREFIXES=('utm_','fbclid','gclid','srsltid','source','sharing_token','tracking_referrer','token','key','code')

def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def clean(s):
 s=s.replace('&amp;','&').rstrip('.,;:!?"\'“”‘’')
 while s.endswith(')') and s.count(')')>s.count('('):s=s[:-1]
 return s
def normal_url(s):
 s=clean(s)
 try:
  u=urllib.parse.urlsplit(s);host=u.netloc.lower().removeprefix('www.');path=u.path.rstrip('/') or '/'
  qs=urllib.parse.parse_qsl(u.query,keep_blank_values=True)
  qs=[(k,v) for k,v in qs if not k.lower().startswith(TRACKING_PREFIXES)]
  return urllib.parse.urlunsplit(('https',host,path,urllib.parse.urlencode(qs),''))
 except ValueError:return s
def clean_doi(s):return re.sub(r'/(?:pdf|meta|full)$','',clean(s).lower())
def identity(s,kind):
 if kind=='doi':return 'doi:'+clean_doi(s)
 if kind=='arxiv':return 'arxiv:'+re.sub(r'v\d+$','',s.lower())
 u=normal_url(s)
 a=ARXIV_RE.search(u)
 if a:return 'arxiv:'+re.sub(r'v\d+$','',a.group(1).lower())
 d=DOI_RE.search(urllib.parse.unquote(u))
 if d:return 'doi:'+clean_doi(d.group(1))
 np=urllib.parse.urlsplit(u)
 npath=re.sub(r'\.(?:epdf|pdf|html)$','',np.path)
 if np.netloc.endswith('nature.com') and re.fullmatch(r'/articles/[sd]\d{5}-\d{2,4}-[a-zA-Z0-9-]+',npath):return 'doi:10.1038/'+npath.rsplit('/',1)[-1].lower()
 return 'url:'+u
def classify(ident):
 if re.search(r'xxxx|yyyy|nnnn|your[_-]?(?:name|username|repo)|example\.(?:com|org)|torus-sens|zenodo\.torus|zenodo\.1234567',ident,re.I):return 'placeholder_or_mock_reference'
 if ident.startswith(('doi:','arxiv:')):return 'external_research_identifier_candidate'
 u=ident[4:];host=(urllib.parse.urlsplit(u).hostname or '').lower().removeprefix('www.');path=urllib.parse.urlsplit(u).path
 if host in ('chatgpt.com','chat.openai.com','sandbox','localhost','127.0.0.1') or host.endswith(('.oaiusercontent.com','.blob.core.windows.net','.amazonaws.com')):return 'project_or_session_internal'
 if host in ['github.com','api.github.com','raw.githubusercontent.com'] and any(s in path.lower() for s in ['genghisdarb','controllergate','torus','halcyon']):return 'project_repository_candidate'
 if host in ['img.shields.io','codecov.io','opencollective.com','readthedocs.org','pypi.org','docs.python.org','numpy.org']:return 'software_service_or_documentation'
 if host in ('zenodo.org','osf.io','figshare.com'):return 'repository_record_identity_unresolved'
 if host in ('github.com','raw.githubusercontent.com','colab.research.google.com','gist.github.com'):return 'software_or_notebook_identity_unresolved'
 if host in ('docs.google.com','drive.google.com','notebooklm.google.com','dropbox.com','onedrive.live.com'):return 'private_or_shared_document_unresolved'
 if any(host==h or host.endswith('.'+h) for h in NEWS_HOSTS):return 'news_press_or_social_candidate'
 if any(host==h or host.endswith('.'+h) for h in PRIMARY_HOSTS):return 'external_research_publication_or_database_candidate'
 if host.endswith(('.edu','.ac.uk')):return 'institutional_primary_or_press_candidate'
 if host.endswith(('.gov','.int')):return 'government_or_institutional_candidate'
 if any(s in host for s in ['wikipedia','mathworld','stackexchange','ncatlab','plato.stanford']):return 'reference_or_encyclopedia_candidate'
 return 'external_or_nonresearch_unresolved'

def docx_text(p):
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'};parts=[];links=[]
 with zipfile.ZipFile(p) as z:
  names=[n for n in z.namelist() if n.startswith('word/') and n.endswith('.xml') and ('document.xml' in n or any(v in n for v in ['footnotes','endnotes','comments','header','footer']))]
  for n in sorted(names,key=lambda v:(v!='word/document.xml',v)):
   rt=ET.fromstring(z.read(n))
   for idx,para in enumerate(rt.findall('.//w:p',ns),1):
    txt=''.join(t.text or '' for t in para.findall('.//w:t',ns))
    if txt:parts.append((n,idx,txt))
  for n in sorted(z.namelist()):
   if n.endswith('.rels'):
    for e in ET.fromstring(z.read(n)):
     target=e.get('Target','')
     if target.startswith(('http://','https://')):links.append((n,e.get('Id'),target))
 text='\n'.join(t for _,_,t in parts)+'\n'
 return text,parts,links

def xlsx_text(p):
 from openpyxl import load_workbook
 w=load_workbook(p,read_only=False,data_only=False);parts=[];links=[];sheets=[]
 for sh in w:
  count=0
  for row in sh:
   for cell in row:
    if cell.value is not None:
     count+=1;parts.append((sh.title,cell.coordinate,str(cell.value).replace('\n',' ')))
    if cell.hyperlink and cell.hyperlink.target:links.append((sh.title,cell.coordinate,cell.hyperlink.target))
  sheets.append({'sheet':sh.title,'rows':sh.max_row,'columns':sh.max_column,'nonempty_cells':count})
 return '\n'.join(t for _,_,t in parts)+'\n',parts,links,sheets

def pdf_text(p):
 from pypdf import PdfReader
 r=PdfReader(p);parts=[];links=[]
 for page_no,page in enumerate(r.pages,1):
  for line_no,line in enumerate((page.extract_text() or '').splitlines(),1):parts.append((page_no,line_no,line))
  for idx,a in enumerate(page.get('/Annots',[])):
   obj=a.get_object();uri=obj.get('/A',{}).get('/URI')
   if uri and str(uri).startswith(('http://','https://')):links.append((page_no,idx,str(uri)))
 return '\n'.join(t for _,_,t in parts)+'\n',parts,links,len(r.pages)

def mht_text(p):
 import email,email.policy
 from html.parser import HTMLParser
 class Extractor(HTMLParser):
  def __init__(self):super().__init__(convert_charrefs=True);self.hidden=0;self.lines=[];self.links=[]
  def handle_starttag(self,tag,attrs):
   if tag in ['script','style']:self.hidden+=1
   d=dict(attrs)
   if tag=='a' and str(d.get('href','')).startswith(('http://','https://')):self.links.append(d['href'])
  def handle_endtag(self,tag):
   if tag in ['script','style']:self.hidden=max(0,self.hidden-1)
  def handle_data(self,data):
   if not self.hidden:
    for line in data.splitlines():
     if line.strip():self.lines.append(line.strip())
 m=email.message_from_bytes(p.read_bytes(),policy=email.policy.default);parts=[];links=[]
 for idx,part in enumerate(m.walk()):
  if part.get_content_type()=='text/html':
   parser=Extractor();parser.feed(part.get_content())
   for line_no,line in enumerate(parser.lines,1):parts.append((idx,line_no,line))
   for aidx,href in enumerate(parser.links):links.append((idx,aidx,href))
   loc=part.get('Content-Location')
   if loc and loc.startswith(('http://','https://')):links.append((idx,'Content-Location',loc))
 return '\n'.join(t for _,_,t in parts)+'\n',parts,links

def run(root,out):
 private=out/'private';private.mkdir(parents=True,exist_ok=True)
 manifest=[];excluded=[];inputs=[];hash_groups={};docxmaps=[]
 originals=sorted((root/'project_sources').iterdir())+sorted((root/'pass4_external_2026_12_03'/'recovered_sources').rglob('*'))+sorted((root/'pass4_external_2026_12_03'/'recovered_later_archives').rglob('*'))
 for p in originals:
  if not p.is_file():continue
  b=p.read_bytes();rel=str(p.relative_to(root));scope='project_source' if p.parent.name=='project_sources' else 'recovered_private_archive_or_catalog';record={'path':rel,'bytes':len(b),'sha256':sha(b),'scope':scope}
  if p.parent.name=='project_sources' and p.name.startswith(('19-','20-')):excluded.append(dict(record,reason='Generic programming/GitHub textbook; outside TORUS research scope.'));continue
  if p.suffix=='.xlsx':
   text,parts,links,sheets=xlsx_text(p);record['spreadsheet_sheets']=sheets
  elif p.suffix=='.pdf':text,parts,links,npage=pdf_text(p);record['pdf_pages']=npage
  elif p.suffix=='.mht':text,parts,links=mht_text(p)
  else:text,parts,links=docx_text(p) if p.suffix=='.docx' else (b.decode('utf-8',errors='replace'),None,[])
  if parts is not None:
   extraction=private/(p.stem+'.txt');extraction.write_text(text,encoding='utf-8')
   locformat={'.xlsx':'extracted_text_line_plus_spreadsheet_sheet_cell','.pdf':'extracted_text_line_plus_pdf_page_line','.mht':'extracted_text_line_plus_mhtml_part_line','.docx':'extracted_text_line_plus_docx_part_paragraph'}[p.suffix]
   record.update(extraction_path=str(extraction.relative_to(root)),extraction_sha256=sha(text.encode()),locator_format=locformat)
   docxmaps.append({'source':rel,'paragraph_map':[{'line':i+1,'part':part,'paragraph':idx} for i,(part,idx,t) in enumerate(parts)],'external_relationships':links})
  else:record['locator_format']='original_text_line'
  record['lines']=len(text.splitlines());record['decoded_characters']=len(text);manifest.append(record)
  inputs.append((record,text,links,parts));hash_groups[record['sha256']]=record
 supplement_candidates=[];skipped=[]
 for scope in ['deep_reassessment','next_pass_2026_12_02','pass3_2026_12_03']:
  for p in sorted((root/scope).rglob('*')):
   if not p.is_file() or p.suffix.lower() not in SUFFIXES:continue
   if any(v in p.parts for v in ['helpers','__pycache__','.git']):skipped.append(str(p.relative_to(root)));continue
   supplement_candidates.append(p)
 # Prefer original lane paths over publication and portability copies.
 supplement_candidates.sort(key=lambda p:(any('public_package' in x or 'portability' in x for x in p.parts),len(p.parts),str(p)))
 duplicates=[]
 for p in supplement_candidates:
  b=p.read_bytes();digest=sha(b);rel=str(p.relative_to(root))
  if digest in hash_groups:
   duplicates.append({'path':rel,'bytes':len(b),'sha256':digest,'identical_to':hash_groups[digest]['path']});continue
  text=b.decode('utf-8',errors='replace');record={'path':rel,'bytes':len(b),'sha256':digest,'scope':'supplemental_cache_or_prior_report','locator_format':'original_text_line','lines':len(text.splitlines()),'decoded_characters':len(text)}
  manifest.append(record);inputs.append((record,text,[],None));hash_groups[digest]=record
 catalog={};private_occ=[];familyhits={k:[] for k in FAMILIES};bib=[]
 cached_manifest={};cached_occ=collections.defaultdict(list);cached_fam={};cached_bib=collections.defaultdict(list)
 if (out/'SOURCE_COVERAGE.json').exists() and (private/'FULL_CANDIDATE_CONTEXTS.json').exists():
  previous=json.loads((out/'SOURCE_COVERAGE.json').read_text());cached_manifest={r['path']:r for r in previous['files']}
  for row in json.loads((private/'FULL_CANDIDATE_CONTEXTS.json').read_text()):cached_occ[row['source']].append(row)
  for k,v in json.loads((private/'NAMED_FAMILY_CONTEXTS.json').read_text()).items():
   cached_fam[k]=collections.defaultdict(list)
   for row in v:cached_fam[k][row['source']].append(row)
  for row in json.loads((private/'BIBLIOGRAPHY_CONTEXTS.json').read_text()):cached_bib[row['source']].append(row)
 def add(raw,kind,record,line,context,extra=None):
  ident=identity(raw,kind)
  loc={'source':record['path'],'source_sha256':record['sha256'],'line':line,'locator_format':record['locator_format'],'scope':record['scope']}
  if extra:loc.update(extra)
  if ident not in catalog:catalog[ident]={'id':ident,'classification':classify(ident),'seen_identifiers':set(),'occurrences':[],'review_status':'discovery_only_not_verified'}
  item=catalog[ident];item['seen_identifiers'].add(clean(raw))
  if loc not in item['occurrences']:item['occurrences'].append(loc)
  private_occ.append({'id':ident,**loc,'raw_identifier':raw,'context':context[:900]})
 for record,text,links,parts in inputs:
  old=cached_manifest.get(record['path'],{})
  if old.get('sha256')==record['sha256'] and old.get('extraction_sha256')==record.get('extraction_sha256'):
   for row in cached_occ[record['path']]:
    raw=row['raw_identifier'];kind='url' if raw.startswith(('http://','https://')) else ('doi' if raw.startswith('10.') else 'arxiv')
    extra={k:v for k,v in row.items() if k not in ['id','raw_identifier','source','source_sha256','line','locator_format','scope','context']}
    add(raw,kind,record,row['line'],row['context'],extra)
   for family in FAMILIES:familyhits[family].extend(cached_fam.get(family,{}).get(record['path'],[]))
   bib.extend(cached_bib.get(record['path'],[]));continue
  lines=text.splitlines()
  active_families={k:p for k,p in COMPILED.items() if p.search(text)}
  for no,line in enumerate(lines,1):
   context=' '.join(lines[max(no-2,0):min(no+1,len(lines))])
   if parts:
    keys=('spreadsheet_sheet','spreadsheet_cell') if 'spreadsheet' in record['locator_format'] else (('pdf_page','pdf_page_line') if 'pdf_page' in record['locator_format'] else (('mhtml_part','mhtml_text_line') if 'mhtml' in record['locator_format'] else ('docx_part','docx_paragraph')))
    extra=dict(zip(keys,parts[no-1][:2]))
   else:extra=None
   for m in URL_RE.finditer(line):add(m.group(), 'url',record,no,context,extra)
   for m in DOI_RE.finditer(line):add(m.group(1),'doi',record,no,context,extra)
   for m in ARXIV_RE.finditer(line):add(m.group(1),'arxiv',record,no,context,extra)
   for family,pat in active_families.items():
    if pat.search(line):familyhits[family].append({'source':record['path'],'source_sha256':record['sha256'],'line':no,'scope':record['scope'],'context':context[:900]})
   if re.search(r'\\bibitem|\\begin\{thebibliography\}|^\s*(?:References|Bibliography|Sources|Works Cited)\s*[:.]?\s*$|\b(?:et al\.|[A-Z][a-z]+, [A-Z]\.).{0,100}\b(?:19|20)\d\d\b',line):bib.append({'source':record['path'],'line':no,'scope':record['scope'],'context':context[:900]})
  for part,rid,target in links:add(target,'url',record,None,target,{'relationship_part_or_sheet':part,'relationship_id_or_cell':rid})
 rows=[]
 for ident,item in sorted(catalog.items()):
  item['seen_identifiers']=sorted(item['seen_identifiers']);item['occurrence_count']=len(item['occurrences']);item['source_count']=len({p['source'] for p in item['occurrences']});rows.append(item)
 save(private/'FULL_CANDIDATE_CONTEXTS.json',private_occ)
 save(private/'NAMED_FAMILY_CONTEXTS.json',familyhits)
 save(private/'BIBLIOGRAPHY_CONTEXTS.json',bib)
 save(private/'DOCX_LOCATOR_MAPS.json',docxmaps)
 # Public candidate catalog omits all archive prose; no private/session URL values.
 withheld=[];public=[]
 for item in rows:
  cls=item['classification']
  if cls in ['project_or_session_internal','private_or_shared_document_unresolved']:
   withheld.append({'identifier_sha256':sha(item['id'].encode()),'classification':cls,'occurrences':item['occurrences']});continue
  # Drop tracking/query strings from public variants; canonical URLs remain above.
  item={**item,'seen_identifiers':sorted(set(normal_url(s) if s.startswith(('http://','https://')) else s for s in item['seen_identifiers']))}
  public.append(item)
 save(private/'ALL_CANDIDATE_IDENTIFIERS.json',rows)
 save(out/'PUBLIC_CANDIDATE_CATALOG.json',public)
 save(out/'WITHHELD_PRIVATE_LINK_LOCATORS.json',withheld)
 fampublic={k:{'count':len(v),'source_count':len({r['source'] for r in v}),'locators':[{key:val for key,val in row.items() if key!='context'} for row in v]} for k,v in familyhits.items()}
 save(out/'NAMED_FAMILY_LOCATORS.json',fampublic)
 save(out/'SOURCE_COVERAGE.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope_note':'Full-file automated candidate scan of the 23 available project research sources and hash-unique textual cached sources/prior-pass artifacts; named-family review is targeted, not proof that every study was identified or read. No inaccessible chat history, media audio/video, excluded textbooks, archive binaries or unprovided files are claimed read.','project_sources_scanned':sum(r['scope']=='project_source' for r in manifest),'supplemental_unique_sources_scanned':sum(r['scope']!='project_source' for r in manifest),'original_bytes_scanned':sum(r['bytes'] for r in manifest),'decoded_lines_scanned':sum(r['lines'] for r in manifest),'candidate_identifiers_total':len(rows),'candidate_classification_counts':dict(collections.Counter(v['classification'] for v in rows)),'public_candidate_count':len(public),'private_link_candidate_count':len(withheld),'raw_identifier_matches':len(private_occ),'deduplicated_file_copies':len(duplicates),'excluded_files':excluded,'noncontent_helpers_excluded':skipped,'files':manifest,'duplicate_files':duplicates,'named_family_hit_counts':{k:len(v) for k,v in familyhits.items()},'bibliography_candidate_lines':len(bib),'method':{'URL_RE':URL_RE.pattern,'DOI_RE':DOI_RE.pattern,'ARXIV_RE':ARXIV_RE.pattern,'named_family_patterns':FAMILIES,'supplemental_suffixes':sorted(SUFFIXES),'normalization':'URL scheme/host normalized, fragments and common tracking parameters removed; DOI case folded; arXiv versions collapsed, original identifiers retained. DOI/arXiv equivalence only merged when explicitly present in the identifier, not inferred by title.'}})
 print(json.dumps({'scanned_sources':len(manifest),'project_sources':sum(v['scope']=='project_source' for v in manifest),'bytes':sum(r['bytes'] for r in manifest),'lines':sum(r['lines'] for r in manifest),'candidate_count':len(rows),'public_count':len(public),'classifications':dict(collections.Counter(v['classification'] for v in rows)),'families':{k:len(v) for k,v in familyhits.items()}},indent=2))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent);args=parser.parse_args();run(args.root,args.out)
