#!/usr/bin/env python3
"""Run the component's bounded checks and write an auditable local receipt."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest

HERE=Path(__file__).resolve().parent


class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.records=[]
    def addSuccess(self,test):
        super().addSuccess(test)
        self.records.append({'test':test.id(),'status':'PASS'})
    def addFailure(self,test,err):
        super().addFailure(test,err)
        self.records.append({'test':test.id(),'status':'FAIL'})
    def addError(self,test,err):
        super().addError(test,err)
        self.records.append({'test':test.id(),'status':'ERROR'})
    def addSkip(self,test,reason):
        super().addSkip(test,reason)
        self.records.append({'test':test.id(),'status':'SKIP','reason':reason})


def main():
    start=time.perf_counter()
    stream=io.StringIO()
    suite=unittest.defaultTestLoader.discover(str(HERE),pattern='test_trustcore.py')
    runner=unittest.TextTestRunner(stream=stream,verbosity=2,resultclass=RecordedResult)
    result=runner.run(suite)
    (HERE/'test_output.txt').write_text(stream.getvalue())
    receipt={
        'created_utc':datetime.now(timezone.utc).isoformat(),
        'scope':'Constructed implementation controls; no external physical validation or universal security claim.',
        'command':'python run_tests.py','python':sys.version,'platform':platform.platform(),
        'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
        'skipped':len(result.skipped),'all_passed':result.wasSuccessful(),
        'elapsed_seconds':time.perf_counter()-start,
        'notes':['One test independently enumerates363 exact rational rounding points.',
                 'Path tests include17 malicious/nonportable paths; test-method count does not count subcases as independent tests.',
                 'Windows fallback code is not claimed executed by a Linux run.'],
        'tests':result.records,
        'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'trustcore.py',HERE/'test_trustcore.py',HERE/'run_tests.py']}
    }
    (HERE/'test_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ['tests_run','failures','errors','skipped','all_passed','elapsed_seconds']}))
    return 0 if result.wasSuccessful() else 1


if __name__=='__main__':
    raise SystemExit(main())
