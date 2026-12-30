"""Build research.csv without replacing original verdicts. Read-only w.r.t. checkout.
Usage from pinned root: python3 -B /.../research_table.py /.../logs /.../out
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import os,csv,hashlib,subprocess,sys,json,collections,re
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
logs=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
assert out.is_dir()
sha256=lambda b: hashlib.sha256(b).hexdigest()
def git(*a):
    return subprocess.check_output(['git','-c','core.commitGraph=false',*a],env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
assert git('rev-parse','HEAD').decode().strip()==sha
def read(path):return json.loads(path.read_text())
def link(d,name):
    f=d/name
    if not f.is_file() or f.stat().st_size==0:return ''
    return 'logs/'+str(f.relative_to(logs))
def logfolder(r,base):
    stem=Path(r['certificate']).stem+'-'+sha256(r['certificate'].encode())[:10]
    assert Path(r['logs']).name==stem
    return base/stem
def check(original,row=None):
    assert original['commit']==sha and not original['tracked_mutation']
    assert not any(v for k,v in original.items() if k.endswith('_mutation'))
    assert original['head_after']==original.get('historical_execution_commit',sha)
    if row is not None:assert row['certificate']==original['certificate'] and row['head_after']==original['head_after']
main=read(logs/'research-all/results.json')
assert main['workers']==3 and main['commit']==sha and main['signal']==0
paths=git('ls-tree','-r','--name-only',sha,'--','02_REGISTRY/research/certificates').decode().splitlines()
expected=set(p for p in paths if p.endswith('.py'))
rows=main['results']
assert {r['certificate'] for r in rows}==expected and len(expected)==len(rows)==464
retry={}
for f in sorted(logs.glob('retry-*/results.json')):
    meta=read(f)
    assert meta['signal']==0 and meta['workers']==1 and meta['commit']==sha
    for row in meta['results']:
        name=row['certificate'];assert name not in retry
        retry[name]=(row,logfolder(row,f.parent))
faults={
 'a4d_affine_relative_solder_action_completion_check.py': ('EXPRESSION','Форма записи','Два выражения равны как многочлены над ℚ. Точное решение λ = 1.','research-controls'),
 'a4d_affine_translation_curvature_action_completion_check.py': ('WITNESS','Ошибочный пример','У обоих векторов квадрат −13. Независимо подобран и проверен другой пример.','research-controls'),
 'a4d_checkerboard_nonlinear_lift_obstruction_check.py': ('AXIS','Ошибочный шаблон','В двух секторах требуется перестановка оси. Для исправленной формулы идеал остаётся тем же.','research-controls'),
 'a4d_primary_full128_information_source_check.py': ('ROUNDOFF','Численная неустойчивость','На двух реализациях BLAS падают разные проверки. С более устойчивым суммированием исходные пороги выдержаны.','full128-sum')}
timers={
 'a4d_resolved_curved_stationary_e2_controlled_normal_gate_check.py': ('controlled-wall',r'exit 0 elapsed (\d+\.\d+)','Отдельный запуск с внутренним лимитом 900 вместо 240 с. Дополнительно проверены восемь решений.'),
 'a4d_resolved_curved_stationary_e2_stationarity_deg_reduce_check.py': ('degree-jacobian',r'ORIGINAL_CHECKS_DONE (\d+\.\d+)','Внутренний лимит 1200 вместо 480 с с тем же запасом. Отдельно вычислены точные производные.')}
exports=[]
for r in sorted(rows,key=lambda r:r['certificate']):
    check(r)
    cert=r['certificate'];original=r['status'];name=Path(cert).name;rev=r['head_after']
    source=Path(cert).read_bytes() if rev==sha else git('show',rev+':'+cert)
    modes=[str(r[k]) for k in ('execution_mode','historical_execution_scope') if k in r]
    modes.extend(k for k in ['historical_input','historical_book_inputs','historical_receipt_inputs','historical_pilot_inputs','isolated_lean_cache'] if k in r)
    if name=='a4d_native_golden_channel_hs_contraction_check.py' and sha256(source)=='375249df9a8cd12146dd33ca699fb8bf8d944afcaf7826b8bb95fa4e0d50723e':
        modes.append('SYMPY_GROUND_TYPES=python')
    folder=logfolder(r,logs/'research-all')
    issue=why=follow=secs=protocol=''
    outcome='Прошёл'
    if original=='PASS':assert r['returncode']==0
    elif original=='TIMEOUT':
        assert r['returncode']==124
        again,path=retry.pop(cert);check(again,r)
        assert again['status']=='PASS' and again['timeout_seconds']==7200
        issue='TIMEOUT';follow='PASS';secs=again['duration_seconds']
        outcome='Прошёл при повторе'
        why='Исходный скрипт и критерии сохранены. Повтор с одним исполнителем и внешним лимитом 7200 с.'
        protocol=link(path,'stdout.log') or link(path,'stderr.log')
    elif original=='FAIL' and name in timers:
        log,pattern,why=timers[name]
        assert 'ABORT_WALL' in (folder/'stderr.log').read_text()
        secs=re.search(pattern,(logs/log).read_text())[1]
        issue='ABORT_WALL';outcome='Прошёл с иным таймером';follow='Отдельная проверка';protocol=link(logs,log)
    elif original=='FAIL' and name in faults:
        issue,outcome,why,log=faults[name];protocol=link(logs,log);follow='Независимая проверка'
    else:raise ValueError((name,original))
    exports.append(dict(cert=name,status=original,outcome=outcome,duration_seconds=r['duration_seconds'],issue=issue,
         problem='yes' if name in faults else 'no',diagnosis=why,timeout_seconds=r['timeout_seconds'],
         returncode=r['returncode'],retry=follow,duration_retry=secs,commit=rev,tracked_mutation=str(r['tracked_mutation']).lower(),
         mode=' · '.join(modes),sha256=sha256(source),source='https://github.com/gvakhrushev/d0_15/blob/'+rev+'/'+cert,
         stdout=link(folder,'stdout.log'),stderr=link(folder,'stderr.log'),retry_log=protocol))
assert not retry
assert collections.Counter(r['status'] for r in exports)=={'PASS':445,'TIMEOUT':13,'FAIL':6}
with (out/'research.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(exports[0]));writer.writeheader();writer.writerows(exports)
for field in ['status','outcome','issue','commit','problem','timeout_seconds']:
    print(field,dict(collections.Counter(r[field] for r in exports)))
print('Modes',sum(bool(r['mode']) for r in exports),dict(collections.Counter(x for r in exports if r['mode'] for x in r['mode'].split(' · '))))
print('Original elapsed sum (worker seconds)',round(sum(r['duration_seconds'] for r in exports),3))
print('Retries',[(r['cert'],r['duration_retry']) for r in exports if r['duration_retry']])
