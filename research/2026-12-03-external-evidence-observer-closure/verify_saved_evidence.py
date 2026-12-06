"""Portable isolated verification of delivered evidence, not external replication."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent
LANES=['bio_ai_lane','observer_inference_lane','physics_sources_lane']
JOBS=[('bio_ai_lane/verify_observer_dynamics.py','bio_ai_lane/INDEPENDENT_VERIFICATION.json'),
      ('bio_ai_lane/verify_root_observer.py','bio_ai_lane/ROOT_OBSERVER_VERIFICATION.json'),
      ('physics_sources_lane/independent_verify.py','physics_sources_lane/PHYSICS_VERIFICATION_RECEIPT.json')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def selected():
 return {str(p.relative_to(ROOT)):sha(p) for lane in LANES for p in (ROOT/lane).rglob('*')
         if p.is_file() and '__pycache__' not in p.parts and 'private' not in p.parts}
before=selected();started=utc()
def run(job):
 script,receipt=job
 with tempfile.TemporaryDirectory(prefix='torus-pass4-check-') as tmp:
  base=Path(tmp);copy=base/'evidence';copy.mkdir();cwd=base/'empty';cwd.mkdir()
  for lane in LANES:shutil.copytree(ROOT/lane,copy/lane,ignore=shutil.ignore_patterns('__pycache__','private'))
  proc=subprocess.run([sys.executable,str(copy/script)],cwd=cwd,text=True,capture_output=True,timeout=120)
  if proc.returncode:raise RuntimeError(script+'\n'+proc.stdout+'\n'+proc.stderr)
  result=json.loads((copy/receipt).read_text())
  assert str(result.get('status','')).upper()=='PASS',(script,result)
  return {'checker':script,'checker_sha256':sha(ROOT/script),'exit_code':0,'fresh_receipt':result,
          'stdout_sha256':hashlib.sha256(proc.stdout.encode()).hexdigest(),'stderr_sha256':hashlib.sha256(proc.stderr.encode()).hexdigest()}
with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(run,JOBS))
assert before==selected(),'Original scientific evidence changed'
integration=json.loads((ROOT/'INTEGRATION_REVIEW.json').read_text())
for path,digest in integration['input_ledgers_sha256'].items():assert sha(ROOT/path)==digest,path
counts=integration['counts'];assert counts['deduplicated_main_works_or_source_families']==88
assert counts['reading_depth_main_records']=={'M':3,'A':44,'S':30,'L':11}
coverage=json.loads((ROOT/'corpus_lane/SOURCE_COVERAGE.json').read_text())
assert len(coverage['files'])==614 and coverage['deduplicated_file_copies']==438
manifest=ROOT/'MANIFEST.json';manifest_count=0
if manifest.exists():
 for row in json.loads(manifest.read_text())['files']:
  assert sha(ROOT/row['path'])==row['sha256'],row['path'];manifest_count+=1
out={'schema':'isolated_scientific_replay.v1','status':'PASS','started_utc':started,'finished_utc':utc(),
     'python':sys.version.split()[0],'independent_scientific_checkers':len(results),
     'scope':'Separate implementations in isolated copies; no external physical replication. Corpus original-source scan requires authorized private source workspace.',
     'original_scientific_files_unchanged':len(before),'source_accounting_hashes_verified':True,
     'manifest_entries_verified':manifest_count,'results':results}
dest=ROOT/'verification';dest.mkdir(exist_ok=True)
(dest/'CLEAN_COPY_VERIFICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))
