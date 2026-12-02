"""Positive, negative and adversarial controls for the corrected core.

All generated files are confined to this component's own directory. These
checks establish implementation behavior for the listed cases, not universal
security, external validation, a physical theory, or benchmark superiority.
"""
from decimal import Decimal
from fractions import Fraction
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import trustcore as tc

HERE = Path(__file__).resolve().parent
TMP = HERE / "_test_tmp"
TMP.mkdir(exist_ok=True)


class JSONTests(unittest.TestCase):
    def test_decimal_numbers_normalize_exactly(self):
        value = tc.strict_loads('{"x":1.2300,"y":-0,"u":"é"}')
        self.assertEqual(tc.canonical_json(value), '{"u":"é","x":1.23,"y":0}'.encode())
        self.assertEqual(tc.canonical_json(tc.strict_loads('[1e100,1e-100]')),
                         ('['+'1'+'0'*100+',0.'+'0'*99+'1]').encode())

    def test_no_rfc8785_claim_or_float_coercion(self):
        self.assertEqual(tc.SERIALIZER, 'trustcore-exact-decimal-json-v1')
        with self.assertRaises(tc.TrustError):
            tc.canonical_json({'x': 0.1})
        self.assertEqual(tc.canonical_json({'x': Decimal('0.1')}), b'{"x":0.1}')

    def test_duplicate_and_escaped_duplicate_keys(self):
        for data in ['{"a":1,"a":2}', r'{"a":1,"\u0061":2}']:
            with self.subTest(data=data), self.assertRaises(tc.TrustError):
                tc.strict_loads(data)

    def test_nonfinite_invalid_utf8_bom_and_surrogates(self):
        for data in [b'NaN',b'Infinity',b'-Infinity',b'{"x":NaN}',b'\xff',b'\xef\xbb\xbf{}',b'"\\ud800"']:
            with self.subTest(data=data), self.assertRaises(tc.TrustError):
                tc.strict_loads(data)

    def test_malformed_or_resource_limited_json(self):
        for data in ['{"x":}', '{} trailing', '1e1001', '1'*1001, '['*70+'0'+']'*70]:
            with self.subTest(data=data[:20]), self.assertRaises(tc.TrustError):
                tc.strict_loads(data)
        with self.assertRaises(tc.TrustError):
            tc.strict_loads(b'12345',max_bytes=4)

    def test_unicode_not_silently_normalized(self):
        self.assertNotEqual(tc.canonical_json({'x':'é'}),tc.canonical_json({'x':'e\u0301'}))

    def test_json_pointer_and_bad_indices(self):
        obj = {'a/b': {'~': [1, 2]}, '': 'empty'}
        self.assertEqual(tc.json_pointer(obj,'/a~1b/~0/1'),2)
        self.assertEqual(tc.json_pointer(obj,'/'),'empty')
        for pointer in ['/a~2b','/a~1b/~0/01','/a~1b/~0/-','/a~1b/~0/2','#/a','/missing']:
            with self.subTest(pointer=pointer), self.assertRaises(tc.TrustError):
                tc.json_pointer(obj,pointer)


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=TMP)
        self.outer = Path(self.temp.name)
        self.root = self.outer/'artifacts'
        self.root.mkdir()
        self.data = {'model_id':'benchmark-A','times':[0,1], 'states':[[1,2],[3,4]], 'units':['m','m']}
        (self.root/'series.json').write_bytes(tc.canonical_json(self.data))
        self.raw = tc.object_spec('series.file.v1','series.json',schema='numeric-series-v1',
                                 assertions=[{'pointer':'/model_id','equals':'benchmark-A'}])
        self.payload = tc.object_spec('series.states.v1','series.json',hash_domain='json-value',
                                     schema='json-any-v1',pointer='/states',
                                     assertions=[{'pointer':'/model_id','equals':'benchmark-A'}])

    def tearDown(self):
        self.temp.cleanup()

    def verify(self, manifest, **kwargs):
        return tc.verify_manifest(self.root,manifest,expected_manifest_sha256=tc.sha256(manifest),**kwargs)

    def test_positive_manifest_final_byte_anchor_and_determinism(self):
        a = tc.build_manifest(self.root,[self.raw,self.payload])
        b = tc.build_manifest(self.root,[self.payload,self.raw])
        self.assertEqual(a,b)
        self.assertFalse(a.endswith(b'\n'))
        result = self.verify(a,expected_specs=[self.payload,self.raw])
        self.assertEqual(result.status,tc.Status.PASS)
        self.assertFalse(result.evidence['anchor_publisher_authenticated_by_library'])

    def test_missing_anchor_is_unresolved_not_self_authenticated(self):
        manifest = tc.build_manifest(self.root,[self.raw])
        result = tc.verify_manifest(self.root,manifest)
        self.assertEqual(result.status,tc.Status.UNRESOLVED)
        self.assertEqual(tc.verify_manifest(self.root,manifest,require_anchor=False).status,tc.Status.PASS)

    def test_final_newline_changes_manifest_anchor(self):
        manifest = tc.build_manifest(self.root,[self.raw])
        result = tc.verify_manifest(self.root,manifest+b'\n',expected_manifest_sha256=tc.sha256(manifest))
        self.assertEqual(result.status,tc.Status.FAIL)
        self.assertIn('ANCHOR_MISMATCH',result.reasons[0])

    def test_missing_and_corrupt_files_fail(self):
        manifest = tc.build_manifest(self.root,[self.raw])
        (self.root/'series.json').write_bytes(b'corrupt')
        self.assertEqual(self.verify(manifest).status,tc.Status.FAIL)
        (self.root/'series.json').unlink()
        self.assertEqual(self.verify(manifest).status,tc.Status.FAIL)

    def test_legitimate_representation_change_raw_fails_payload_passes(self):
        raw_manifest = tc.build_manifest(self.root,[self.raw])
        payload_manifest = tc.build_manifest(self.root,[self.payload])
        (self.root/'series.json').write_text(json.dumps(self.data,indent=4)+'\n')
        self.assertEqual(self.verify(raw_manifest).status,tc.Status.FAIL)
        self.assertEqual(self.verify(payload_manifest).status,tc.Status.PASS)
        self.assertEqual(tc.compare_numeric(self.data['states'],self.data['states'],atol=0).status,tc.Status.PASS)

    def test_unselected_metadata_is_not_claimed_covered(self):
        manifest = tc.build_manifest(self.root,[self.payload])
        self.data['units']=['unasserted','metadata']
        (self.root/'series.json').write_bytes(tc.canonical_json(self.data))
        self.assertEqual(self.verify(manifest).status,tc.Status.PASS)
        self.assertIn('Only named objects',self.verify(manifest).evidence['scope'])

    def test_semantic_model_binding_catches_wrong_label(self):
        manifest = tc.build_manifest(self.root,[self.payload])
        self.data['model_id']='benchmark-B'
        (self.root/'series.json').write_bytes(tc.canonical_json(self.data))
        result=self.verify(manifest)
        self.assertEqual(result.status,tc.Status.FAIL)
        self.assertIn('Assertion failed',result.reasons[0])
        with self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[self.payload])

    def test_changed_object_label_or_domain_cannot_replace_external_contract(self):
        manifest = tc.strict_loads(tc.build_manifest(self.root,[self.payload]))
        manifest['objects'][0]['object_id']='different.claim'
        changed=tc.canonical_json(manifest)
        result=self.verify(changed,expected_specs=[self.payload])
        self.assertEqual(result.status,tc.Status.FAIL)
        self.assertIn('CONTRACT_MISMATCH',result.reasons[0])

    def test_bool_is_not_semantically_equal_to_number(self):
        spec=tc.object_spec('bad.assertion','series.json',schema='json-object-v1',
                            assertions=[{'pointer':'/times/1','equals':True}])
        with self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[spec])

    def test_schema_failures_and_nonfinite_data(self):
        original=copy.deepcopy(self.data)
        bads=[{**original,'times':[0,0]}, {**original,'states':[[1],[2,3]]},
              {**original,'states':[[True,2],[3,4]]}, {**original,'times':[],'states':[]}]
        manifest=tc.build_manifest(self.root,[self.raw])
        for data in bads:
            (self.root/'series.json').write_bytes(tc.canonical_json(data))
            with self.subTest(data=data):
                self.assertEqual(self.verify(manifest).status,tc.Status.FAIL)
        (self.root/'series.json').write_text('{"times":[0,1],"states":[[NaN],[0]]}')
        self.assertEqual(self.verify(manifest).status,tc.Status.FAIL)

    def test_malicious_manifest_paths_fail_before_file_read(self):
        base=tc.strict_loads(tc.build_manifest(self.root,[self.raw]))
        badpaths=['../outside','/etc/passwd','C:/Windows/file','a\\b','a//b','./a','a/../b',
                  'x\x00y','NUL.txt','COM1','COM¹.txt','CONIN$','x.','x ','e\u0301.txt','a:b','a|b']
        for path in badpaths:
            manifest=copy.deepcopy(base)
            manifest['objects'][0]['path']=path
            with self.subTest(path=path), patch.object(tc,'_read_rooted') as reader:
                result=self.verify(tc.canonical_json(manifest))
                self.assertEqual(result.status,tc.Status.FAIL)
                reader.assert_not_called()

    def test_case_aliases_duplicate_ids_and_self_reference(self):
        for specs in [[self.raw,self.raw], [self.raw,tc.object_spec('other','SERIES.JSON')]]:
            with self.subTest(specs=specs),self.assertRaises(tc.TrustError):
                tc.build_manifest(self.root,specs)
        with self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[self.raw],manifest_relative_path='series.json')

    @unittest.skipUnless(hasattr(os,'symlink'),'symlink unavailable')
    def test_file_and_directory_symlink_rejected(self):
        (self.outer/'outside.txt').write_bytes(b'outside root')
        (self.root/'link.txt').symlink_to(self.outer/'outside.txt')
        (self.root/'nested').symlink_to(self.outer,target_is_directory=True)
        for path in ['link.txt','nested/outside.txt']:
            with self.subTest(path=path),self.assertRaises(tc.TrustError):
                tc.build_manifest(self.root,[tc.object_spec('link',path)])

    @unittest.skipUnless(hasattr(os,'mkfifo') and hasattr(os,'O_NOFOLLOW'),'POSIX FIFO required')
    def test_fifo_rejected_without_blocking(self):
        os.mkfifo(self.root/'pipe')
        with self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[tc.object_spec('fifo','pipe')])

    def test_size_limit_and_total_snapshot_limit(self):
        with self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[self.raw],max_bytes=4)
        (self.root/'a').write_bytes(b'1234')
        (self.root/'b').write_bytes(b'5678')
        with patch.object(tc,'MAX_TOTAL_BYTES',6),self.assertRaises(tc.TrustError):
            tc.build_manifest(self.root,[tc.object_spec('a','a'),tc.object_spec('b','b')])

    def test_unknown_schema_serializer_digest_and_extra_fields(self):
        base=tc.strict_loads(tc.build_manifest(self.root,[self.raw]))
        for key,value in [('serializer','RFC8785'),('schema','invented'),('sha256','g'*64),('size_bytes',-1),('unknown','x')]:
            manifest=copy.deepcopy(base)
            manifest['objects'][0][key]=value
            with self.subTest(key=key):
                self.assertEqual(self.verify(tc.canonical_json(manifest)).status,tc.Status.FAIL)


class NumericTests(unittest.TestCase):
    def test_numeric_tolerance_positive_negative_and_reference_scaling(self):
        self.assertEqual(tc.compare_numeric(['1.001'],['1'],atol='0.001').status,tc.Status.PASS)
        self.assertEqual(tc.compare_numeric(['1.002'],['1'],atol='0.001').status,tc.Status.FAIL)
        self.assertEqual(tc.compare_numeric(['101'],['100'],atol=0,rtol='0.01').status,tc.Status.PASS)

    def test_bad_shape_bool_float_tolerance_or_empty(self):
        cases=[([1],[[1]],0),([True],[1],0),([0.1],[Decimal('.1')],0),([1],[1],-1)]
        for a,b,tol in cases:
            with self.subTest(a=a,b=b):
                self.assertEqual(tc.compare_numeric(a,b,atol=tol).status,tc.Status.FAIL)
        self.assertEqual(tc.compare_numeric([],[],atol=0).status,tc.Status.UNRESOLVED)

    def test_cyclic_python_array_rejected(self):
        cyclic=[]
        cyclic.append(cyclic)
        self.assertEqual(tc.compare_numeric(cyclic,cyclic,atol=0).status,tc.Status.FAIL)

    def test_allowed_refinement_counterexample_classified_correctly(self):
        y0=Fraction(-1967,6000)
        exact=y0+Fraction(1,3)
        endpoints=[]
        for n in [500,1000]:
            h=Fraction(1,n)
            endpoint=y0+sum((h*(k*h)**2 for k in range(n)),Fraction(0))
            self.assertEqual(endpoint,exact-h/2+h*h/6)
            endpoints.append(endpoint)
            self.assertEqual(tc.compare_numeric(endpoint,exact,atol='0.005').status,tc.Status.PASS)
        self.assertEqual(tc.certify_rounding_cell(endpoints,'0.01').status,tc.Status.UNRESOLVED)
        bins=[tc.certify_rounding_cell([x,x],'0.01').evidence['rounded_value'] for x in endpoints]
        self.assertEqual(bins,['0','1/100'])

    def test_tolerance_relation_not_transitive(self):
        self.assertEqual(tc.compare_numeric('0','0.75',atol=1).status,tc.Status.PASS)
        self.assertEqual(tc.compare_numeric('0.75','1.5',atol=1).status,tc.Status.PASS)
        self.assertEqual(tc.compare_numeric('0','1.5',atol=1).status,tc.Status.FAIL)

    def test_rounding_positive_boundary_ties_and_negative_values(self):
        for interval,expected,status in [(['.001','.004'],'0',tc.Status.PASS),
               (['.0049','.0051'],None,tc.Status.UNRESOLVED),
               (['.005','.005'],'0',tc.Status.PASS),
               (['.015','.025'],'1/50',tc.Status.PASS),
               (['-.015','-.015'],'-1/50',tc.Status.PASS)]:
            with self.subTest(interval=interval):
                result=tc.certify_rounding_cell(interval,'.01')
                self.assertEqual(result.status,status)
                if expected is not None:self.assertEqual(result.evidence['rounded_value'],expected)

    def test_expand_exact_solution_enclosure_by_numerical_error(self):
        self.assertEqual(tc.certify_rounding_cell(['.006','.007'],'.01').status,tc.Status.PASS)
        self.assertEqual(tc.certify_rounding_cell(['.006','.007'],'.01',numerical_radius='.002').status,tc.Status.UNRESOLVED)

    def test_rounding_exact_rational_matches_independent_nearest_grid_oracle(self):
        checks=0
        for quantum in [Fraction(1,100),Fraction(2,7),Fraction(1)]:
            for n in range(-60,61):
                x=quantum*Fraction(n,6)
                # Enumerate candidate grid points; ties go to the even index.
                candidates=range(-12,13)
                k=min(candidates,key=lambda k:(abs(x-k*quantum),k%2))
                result=tc.certify_rounding_cell([x,x],quantum)
                self.assertEqual(Fraction(result.evidence['rounded_value']),k*quantum)
                checks+=1
        self.assertEqual(checks,363)

    def test_invalid_intervals_and_nonfinite_rejected(self):
        for interval,q in [([1,0],1),([0,1],0),([0,1],-1),('01',1),([0,float('nan')],1)]:
            with self.subTest(interval=interval,q=q):
                self.assertEqual(tc.certify_rounding_cell(interval,q).status,tc.Status.FAIL)

    def test_initial_uncertainty_amplification_not_cured_by_precision(self):
        result=tc.propagate_linear_uncertainty(initial_radius='.75',amplification=2,
                 accumulated_numerical_radius=0,output_tolerance=1)
        self.assertEqual(result.status,tc.Status.UNRESOLVED)
        self.assertEqual(result.evidence['output_bound'],'3/2')
        # Here the exact linear flow actually attains the bound: a separate
        # numerical comparison correctly fails, unlike a mere upper bound.
        self.assertEqual(tc.compare_numeric('1.5',0,atol=1).status,tc.Status.FAIL)
        self.assertEqual(tc.propagate_linear_uncertainty(initial_radius='.25',amplification=2,
                         output_tolerance=1).status,tc.Status.PASS)


class ClaimTests(unittest.TestCase):
    def result(self,category,status=tc.Status.PASS):
        return tc.Result(status,'explicit local check',('A declared test result.',),{},category)

    def test_byte_pass_cannot_authorize_physics(self):
        for category in ['numerical_agreement','model_validation','claim_validity']:
            result=tc.evaluate_claim('stronger claim',{'hash':'byte_integrity'},
                                    {'hash':self.result('byte_integrity')},category=category)
            self.assertEqual(result.status,tc.Status.UNRESOLVED)

    def test_typed_checklist_pass_failure_missing_unresolved(self):
        contract={'bytes':'byte_integrity','domain':'claim_validity'}
        good={'bytes':self.result('byte_integrity'),'domain':self.result('claim_validity')}
        self.assertEqual(tc.evaluate_claim('registered claim',contract,good).status,tc.Status.PASS)
        for status,expected in [(tc.Status.FAIL,tc.Status.FAIL),(tc.Status.UNRESOLVED,tc.Status.UNRESOLVED)]:
            data={**good,'domain':self.result('claim_validity',status)}
            self.assertEqual(tc.evaluate_claim('registered claim',contract,data).status,expected)
        self.assertEqual(tc.evaluate_claim('registered claim',contract,{'bytes':good['bytes']}).status,tc.Status.UNRESOLVED)

    def test_wrong_type_empty_contract_and_bad_receipt_rejected(self):
        self.assertEqual(tc.evaluate_claim('claim',{'domain':'claim_validity'},
                  {'domain':self.result('byte_integrity')}).status,tc.Status.FAIL)
        self.assertEqual(tc.evaluate_claim('claim',{},{}).status,tc.Status.FAIL)
        with self.assertRaises(tc.TrustError):
            tc.Result(tc.Status.PASS,'claim',('why',),{'nan':float('nan')})
        with self.assertRaises(tc.TrustError):
            tc.Result(tc.Status.PASS,'claim','bad reason container')

    def test_stale_claim_receipt_rejected_and_truthiness_forbidden(self):
        stale=self.result('claim_validity')
        result=tc.evaluate_claim('current scientific claim',{'check':'claim_validity'},{'check':stale},
                                 expected_claims={'check':'different, current-case-specific test'})
        self.assertEqual(result.status,tc.Status.FAIL)
        with self.assertRaises(TypeError):
            bool(stale)

    def test_same_named_receipt_from_wrong_model_or_manifest_is_rejected(self):
        check=tc.Result(tc.Status.PASS,'same check name',('Passed the declared check.',),
                        {'model_id':'A','manifest_sha256':'a'*64},'claim_validity')
        valid=tc.evaluate_claim('model A claim',{'domain':'claim_validity'},{'domain':check},
                 expected_claims={'domain':'same check name'},
                 expected_context={'domain':{'model_id':'A','manifest_sha256':'a'*64}})
        self.assertEqual(valid.status,tc.Status.PASS)
        for context in [{'model_id':'B'},{'manifest_sha256':'b'*64},{'absent':'required'}]:
            with self.subTest(context=context):
                result=tc.evaluate_claim('different model claim',{'domain':'claim_validity'},{'domain':check},
                    expected_claims={'domain':'same check name'},expected_context={'domain':context})
                self.assertEqual(result.status,tc.Status.FAIL)

    def test_receipt_key_coercion_cycles_and_invalid_category_fail_closed(self):
        for ev in [{1:'numeric key','1':'text key'}, {'bad':'\ud800'}]:
            with self.subTest(evidence=repr(ev)),self.assertRaises(tc.TrustError):
                tc.Result(tc.Status.PASS,'claim',('reason',),ev)
        cyclic={}
        cyclic['cycle']=cyclic
        with self.assertRaises(tc.TrustError):
            tc.Result(tc.Status.PASS,'claim',('reason',),cyclic)
        self.assertEqual(tc.evaluate_claim('claim',{'x':'claim_validity'},{},category=[]).status,tc.Status.FAIL)


class CLITests(unittest.TestCase):
    setUp=ArtifactTests.setUp
    tearDown=ArtifactTests.tearDown
    def run_cli(self,*args):
        return subprocess.run([sys.executable,str(HERE/'trustcore.py'),*args],capture_output=True,
                              cwd=HERE,timeout=5)

    def test_cli_create_and_verify_status_codes(self):
        specs=self.outer/'specs.json'
        specs.write_bytes(tc.canonical_json([self.raw]))
        created=self.run_cli('create','--root',str(self.root),'--specs',str(specs))
        self.assertEqual(created.returncode,0)
        self.assertFalse(created.stdout.endswith(b'\n'))
        manifest=self.outer/'manifest.json'
        manifest.write_bytes(created.stdout)
        common=['verify','--root',str(self.root),'--manifest',str(manifest)]
        unanchored=self.run_cli(*common)
        self.assertEqual(unanchored.returncode,2)
        self.assertEqual(json.loads(unanchored.stdout)['status'],'UNRESOLVED')
        passed=self.run_cli(*common,'--expected-sha256',tc.sha256(created.stdout))
        self.assertEqual(passed.returncode,0)
        (self.root/'series.json').write_bytes(b'corrupt')
        failed=self.run_cli(*common,'--expected-sha256',tc.sha256(created.stdout))
        self.assertEqual(failed.returncode,1)
        self.assertEqual(json.loads(failed.stdout)['status'],'FAIL')
        (self.root/'series.json').unlink()
        missing=self.run_cli(*common,'--expected-sha256',tc.sha256(created.stdout))
        self.assertEqual(missing.returncode,1)

    def test_cli_schema_failure_no_fake_manifest_and_rounding_unresolved(self):
        specs=self.outer/'bad.json'
        specs.write_bytes(b'{"duplicate":1,"duplicate":2}')
        result=self.run_cli('create','--root',str(self.root),'--specs',str(specs))
        self.assertEqual(result.returncode,1)
        self.assertEqual(result.stdout,b'')
        self.assertEqual(json.loads(result.stderr)['status'],'FAIL')
        rounding=self.run_cli('rounding-cell','--lo','.0049','--hi','.0051','--quantum','.01')
        self.assertEqual(rounding.returncode,2)
        self.assertEqual(json.loads(rounding.stdout)['status'],'UNRESOLVED')

    def test_cli_semantic_failure_with_unchanged_selected_payload(self):
        manifest=tc.build_manifest(self.root,[self.payload])
        path=self.outer/'manifest.json'
        path.write_bytes(manifest)
        self.data['model_id']='wrong benchmark'
        (self.root/'series.json').write_bytes(tc.canonical_json(self.data))
        result=self.run_cli('verify','--root',str(self.root),'--manifest',str(path),
                            '--expected-sha256',tc.sha256(manifest))
        self.assertEqual(result.returncode,1)
        self.assertIn('Assertion failed',json.loads(result.stdout)['reasons'][0])


if __name__=='__main__':
    unittest.main(verbosity=2)
