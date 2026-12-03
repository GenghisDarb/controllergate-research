"""Exploratory, frozen-design comparison of two historical TLD scalar operators.

No project notebook is executed wholesale. The optional source parity check extracts
only named functions after their code was inspected. Public replay uses INPUT_LADDER.
"""
from __future__ import annotations
import ast, csv, hashlib, json, platform
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20261202
B = 4096
TOL = 1e-12

def digest(a):
    a=np.asarray(a,dtype='<f8')
    return hashlib.sha256(a.tobytes()).hexdigest()

def window_scores(x, ns):
    x=np.asarray(x,float)
    if x.ndim==1:x=x[None,:]
    L=x.shape[-1]
    # Independent vectorization of the notebook's direct cyclic-window sums.
    out=[]
    for n in ns:
        s=np.stack([np.sum(x[:,(np.arange(n)+i)%L],axis=-1) for i in range(L)],axis=-1)
        k=np.round(s)
        out.append(np.sqrt(np.mean(((s-k)/np.maximum(1.,np.abs(k)))**2,axis=-1)))
    return np.stack(out,axis=-1)

def lag_scores(x,ns,cyclic=False):
    x=np.asarray(x,float)
    if x.ndim==1:x=x[None,:]
    return np.stack([np.sqrt(np.mean((np.roll(x,-n,axis=-1)-x if cyclic else x[:,n:]-x[:,:-n])**2,axis=-1)) for n in ns],axis=-1)

def source_functions(path,names):
    nb=json.loads(path.read_text())
    code='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
    nodes=[n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert set(n.name for n in nodes)==set(names)
    env={'np':np}
    prefix=ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[prefix]+nodes,type_ignores=[])),str(path),'exec'),env)
    return env

def reference_window(x,n):
    L=len(x);s=np.array([sum(x[(i+j)%L] for j in range(n)) for i in range(L)])
    k=np.round(s)
    return float(np.sqrt(np.mean(((s-k)/np.maximum(1,np.abs(k)))**2)))

def stats(scores,ns):
    i14=ns.index(14);i15=ns.index(15)
    others=[i for i,n in enumerate(ns) if n!=14]
    return np.stack([scores[:,i15]-scores[:,i14],np.min(scores[:,others],axis=1)-scores[:,i14]],axis=-1)

def summarize(null,observed,ns,label,order,score_fn):
    ds=stats(null,ns);obs=stats(observed[None,:],ns)[0]
    winners=np.asarray(ns)[np.argmin(null,axis=1)]
    rr=[]
    for j,name in enumerate(['score15_minus_score14','fourteen_winner_margin']):
        hits=int(np.sum(ds[:,j]>=obs[j]-TOL))
        rr.append({'statistic':name,'observed':float(obs[j]),'tail_count_ge':hits,'draws':B,'plusone_p':(hits+1)/(B+1),'null_quantiles':dict(zip(['min','q01','q05','median','q95','q99','max'],map(float,np.quantile(ds[:,j],[0,.01,.05,.5,.95,.99,1]))))})
    return {'operator':score_fn,'order':order,'null':label,'N_grid':ns,'observed_winner_N':int(ns[int(np.argmin(observed))]),'observed_curve':{str(n):float(s) for n,s in zip(ns,observed)},'null_winner_counts':{str(int(n)):int(np.sum(winners==n)) for n in np.unique(winners)},'tests':rr,'null_score_matrix_sha256':digest(null),'half_lag_score_null_range':[float(np.min(null[:,ns.index(14)])),float(np.max(null[:,ns.index(14)]))]}

def main():
    data=json.loads((HERE/'INPUT_LADDER.json').read_text())
    values=np.array([r['value'] for r in data['rows']],float)
    sigma=np.array([r['sigma'] for r in data['rows']],float)
    names=[r['name'] for r in data['rows']]
    assert len(values)==14 and np.all(values>0) and np.all(sigma>0)
    checks=[];records=[];direct=[];draws={}
    src25=HERE/'source_cache/Notebook25_P7_Closure_Discrimination_Gate.ipynb'
    src26=HERE/'source_cache/TORUS_Ladder_Dynamics_VI_Notebook_26.ipynb'
    e25=source_functions(src25,['score_window']) if src25.exists() else None
    e26=source_functions(src26,['effective_N_list','scan_rms_by_N_safe','scan_rms_by_N_cyclic']) if src26.exists() else None
    rng=np.random.default_rng(SEED)
    for order,perm in [('original',np.arange(14)),('name_sorted',np.argsort(names))]:
        v=values[perm];s=sigma[perm]
        z25=np.concatenate([np.log10(v),np.log10(s/v)])
        z26=np.concatenate([np.log(v),np.log(s)])
        n25=list(range(6,29));n26=list(range(6,19));ncyc=list(range(6,28))
        obs25=window_scores(z25,n25)[0]
        obs26=lag_scores(z26,n26)[0];obsc=lag_scores(z26,n26,True)[0]
        obscfull=lag_scores(z26,ncyc,True)[0]
        for ns,fn,x in [(n25,window_scores,z25),(n26,lag_scores,z26)]:
            ref=np.array([reference_window(x,n) if fn is window_scores else np.sqrt(np.mean((x[n:]-x[:-n])**2)) for n in ns])
            err=float(np.max(np.abs(fn(x,ns)[0]-ref)))
            assert err<TOL;checks.append({'kind':'independent_scalar_parity','operator':fn.__name__,'order':order,'max_abs_error':err})
        if e25:
            err=float(np.max(np.abs(obs25-np.array([e25['score_window'](z25,n) for n in n25]))))
            assert err<TOL;checks.append({'kind':'original_notebook25_parity','order':order,'max_abs_error':err})
        if e26:
            for cyc,obs in [(False,obs26),(True,obsc)]:
                f=e26['scan_rms_by_N_cyclic' if cyc else 'scan_rms_by_N_safe']
                original=f(z26,list(range(6,28)),10)
                err=float(np.max(np.abs(obs-np.array([original[n] for n in n26]))))
                assert err<TOL;checks.append({'kind':'original_notebook26_parity','cyclic':cyc,'order':order,'max_abs_error':err})
        half=float(np.sqrt(np.mean(np.log(s/v)**2)))
        assert abs(half-obs26[n26.index(14)])<TOL and abs(half-obsc[n26.index(14)])<TOL
        checks.append({'kind':'half_lag_identity','order':order,'rms_log_relative_uncertainty':half})
        for transform,label in [(np.roll(z25,3),'rotation'),(z25[::-1],'reversal')]:
            err=float(np.max(np.abs(window_scores(transform,n25)[0]-obs25)))
            assert err<TOL;checks.append({'kind':'N25_'+label+'_invariance','order':order,'max_abs_error':err})
        direct.append({'order':order,'N25_original_grid_winner':int(np.arange(6,15)[np.argmin(obs25[:9])]),'N25_expanded_excluding_full_winner':int(np.arange(6,28)[np.argmin(obs25[:-1])]),'N25_expanded_including_full_winner':int(np.arange(6,29)[np.argmin(obs25)]),'N25_full_length_score':float(obs25[-1]),'N25_curve':{str(n):float(s) for n,s in zip(n25,obs25)},'N26_original_linear_winner':int(np.arange(6,15)[np.argmin(obs26[:9])]),'N26_expanded_linear_winner':int(n26[np.argmin(obs26)]),'N26_original_cyclic_winner':int(np.arange(6,15)[np.argmin(obsc[:9])]),'N26_expanded_cyclic_winner':int(n26[np.argmin(obsc)]),'N26_cyclic_all_supported_diagnostic_winner':int(ncyc[np.argmin(obscfull)]),'N26_linear_curve':{str(n):float(s) for n,s in zip(n26,obs26)},'N26_cyclic_curve':{str(n):float(s) for n,s in zip(ncyc,obscfull)}})
        for null in ['full_permutation','within_blocks_independent','paired_constants']:
            inds=[]
            for _ in range(B):
                if null=='full_permutation':idx=rng.permutation(28)
                elif null=='within_blocks_independent':idx=np.concatenate([rng.permutation(14),14+rng.permutation(14)])
                else:
                    p=rng.permutation(14);idx=np.concatenate([p,14+p])
                inds.append(idx)
            inds=np.asarray(inds);a=z25[inds];b=z26[inds]
            ms25=window_scores(a,n25)
            err=float(np.max(np.abs(ms25[:,-1]-obs25[-1])))
            assert err<TOL;checks.append({'kind':'full_window_permutation_invariance','order':order,'null':null,'max_abs_error':err})
            variants=[('N25_integer_window',ms25[:,:-1],obs25[:-1],n25[:-1]),('N26_linear_lag',lag_scores(b,n26),obs26,n26),('N26_cyclic_lag',lag_scores(b,n26,True),obsc,n26)]
            for label,m,obs,ns in variants:
                records.append(summarize(m,obs,ns,null,order,label))
                draws[f'{order}__{null}__{label}']=stats(m,ns)
    for rec in records:
        if rec['null']=='paired_constants' and rec['operator'].startswith('N26'):
            assert rec['half_lag_score_null_range'][1]-rec['half_lag_score_null_range'][0]<TOL
    result={'schema':'tld_type_preserving_null_comparison.v1','seed':SEED,'trials_per_null':B,'exploratory':True,'independent_base_inputs':1,'source_notebooks_checked':bool(e25 and e26),'numpy':np.__version__,'python':platform.python_version(),'spec_hashes':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['FROZEN_SPEC.json','FROZEN_SPEC_LATER_OPERATOR.json']},'input_sha256':hashlib.sha256((HERE/'INPUT_LADDER.json').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'checks':checks,'direct':direct,'comparisons':records,'scope':'Two saved scalar diagnostics; candidate-window size is not an established physical dimension. All multiple null comparisons are exploratory and unadjusted.'}
    (HERE/'COMPARISON_RESULTS.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    np.savez_compressed(HERE/'NULL_PRIMARY_STATISTICS.npz',**draws)
    print(json.dumps({'source_parity':bool(e25 and e26),'checks':len(checks),'direct':[{k:v for k,v in d.items() if not isinstance(v,dict)} for d in direct],'comparisons':[{'operator':r['operator'],'order':r['order'],'null':r['null'],'winner':r['observed_winner_N'],'tests':[(t['statistic'],t['observed'],t['plusone_p']) for t in r['tests']]} for r in records]},indent=2))

if __name__=='__main__':main()
