"""Run separate scientific checkers in isolated copies, preserving saved evidence."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import importlib.metadata
import json
import shutil
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'verification'
OUT.mkdir(exist_ok=True)
JOBS=[
 ('context_contract_lane/independent_verify.py','context_contract_lane/INDEPENDENT_VERIFICATION.json'),
 ('changing_context_lane/verify_changing_context.py','changing_context_lane/INDEPENDENT_VERIFICATION.json'),
 ('kinetic_lane/verify_kinetics.py','kinetic_lane/INDEPENDENT_VERIFICATION.json'),
 ('kinetic_lane/verify_driven_ring.py','kinetic_lane/DRIVEN_RING_VERIFICATION.json'),
 ('kinetic_lane/verify_observer_correlations.py','kinetic_lane/OBSERVER_TEST_VERIFICATION.json'),
 ('weak_field_lane/independent_weak_field_review.py','weak_field_lane/INDEPENDENT_REVIEW.json'),
 ('reviews/replay_post_review_companion.py','reviews/POST_REVIEW_COMPANION_WITNESS.json'),
]
DIRS=['context_contract_lane','changing_context_lane','kinetic_lane','weak_field_lane','reviews']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()

original={str(p.relative_to(ROOT)):digest(p) for name in DIRS for p in (ROOT/name).rglob('*')
          if p.is_file() and '__pycache__' not in p.parts}
started=utc()
def run(job):
 script,receipt=job
 with tempfile.TemporaryDirectory(prefix='torus-pass3-replay-') as temporary:
  base=Path(temporary);source=base/'source';source.mkdir()
  for name in DIRS:
   shutil.copytree(ROOT/name,source/name,ignore=shutil.ignore_patterns('__pycache__'))
  cwd=base/'empty_working_directory';cwd.mkdir()
  t=time.monotonic()
  proc=subprocess.run([sys.executable,str(source/script)],cwd=cwd,capture_output=True,text=True,timeout=180)
  result={'checker':script,'exit_code':proc.returncode,'elapsed_seconds':round(time.monotonic()-t,4),
   'checker_sha256':digest(ROOT/script),'working_directory':'separate empty temporary directory',
   'stdout_sha256':hashlib.sha256(proc.stdout.encode()).hexdigest(),'stderr_sha256':hashlib.sha256(proc.stderr.encode()).hexdigest()}
  result['stdout']=proc.stdout.strip()
  if proc.stderr:result['stderr']=proc.stderr.strip()
  if proc.returncode:raise RuntimeError(json.dumps(result))
  path=source/receipt
  assert path.exists(),receipt
  result['fresh_receipt']=json.loads(path.read_text())
  return result

with ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(run,JOBS))
after={str(p.relative_to(ROOT)):digest(p) for name in DIRS for p in (ROOT/name).rglob('*')
       if p.is_file() and '__pycache__' not in p.parts}
assert original==after,'Published evidence changed during isolated verification'
versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','sympy','mpmath','matplotlib','reportlab','pypdf']}
out={'schema':'clean_copy_replay.v1','started_utc':started,'finished_utc':utc(),'status':'PASS',
     'scope':'Same-session independent implementations; not external replication or physical experiments',
     'all_original_lane_bytes_preserved':True,'original_file_count':len(original),
     'python':sys.version.split()[0],'packages':versions,'results':results}
(OUT/'CLEAN_COPY_VERIFICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'status':'PASS','independent_commands':len(results),'original_files_preserved':len(original),
                  'checks':[{'checker':x['checker'],'elapsed_seconds':x['elapsed_seconds']} for x in results]},indent=2))
