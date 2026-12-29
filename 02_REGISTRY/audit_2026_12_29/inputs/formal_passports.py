"""Audit the 17 PASSPORT-CLOSED references. Isolated input changes, unedited executables.
Test only the named Python certificate. No claim about other project validators.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import hashlib,csv,json,subprocess,tempfile,sys,io
import sympy as s
E=Path(__file__).resolve().parent
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==sha
def at(name):
    data=subprocess.check_output(['git','show',sha+':'+name])
    assert Path(name).read_bytes()==data,name
    return data
url='https://github.com/gvakhrushev/d0_15/blob/'+sha+'/'
reg='02_REGISTRY/claims.csv'
guard='vp_constrained_hamiltonian_embedding_passport.py'
L='03_FORMALIZATION/D0/Bridge/ConstrainedHamiltonianEmbeddingPassport.lean'
doc=at(L).decode()
A=list(csv.DictReader(io.StringIO(at(reg).decode('utf-8-sig'))))
F=[r for r in A if r['release_status']=='PASSPORT-CLOSED']
assert len(F)==17 and len(set(r['python_cert'] for r in F))==11
G=[r for r in F if r['python_cert']==guard]
assert len(G)==4
def smoke(script,files,expected):
    path='04_CERTIFICATES/'+script
    with tempfile.TemporaryDirectory() as task:
        t=Path(task)
        for rel,data in {path:at(path),**files}.items():
            (t/rel).parent.mkdir(parents=True,exist_ok=True);(t/rel).write_bytes(data)
        p=subprocess.run([sys.executable,'-I','-S','-B',path],cwd=t,capture_output=True)
        if expected:assert p.returncode==0 and b'PASS_' in p.stdout,p.stderr
        else:assert p.returncode!=0 and b'AssertionError' in p.stderr,p.stderr
        return dict(rc=p.returncode,output_sha256=hashlib.sha256(p.stdout).hexdigest(),
                    last=(p.stdout if expected else p.stderr).decode().strip().splitlines()[-1])
def registry(cid='',change=None):
    st=io.StringIO(newline='')
    w=csv.DictWriter(st,fieldnames=list(A[0]));w.writeheader()
    for r in A:
        if r['claim_id']!=cid:w.writerow(r)
        elif change is not None:w.writerow({**r,**change})
    return st.getvalue().encode()
def trial(data,ok,text=doc):return smoke(guard,{L:text.encode(),reg:data},ok)
runs={'baseline':trial(at(reg),True)}
S=runs['baseline']['output_sha256']
for i,r in enumerate(G):
    cid=r['claim_id']
    res=trial(registry(cid,{'release_status':'CORE-FORMALIZED'}),i>0)
    runs['status '+cid]=res
    if i>0:assert S==res['output_sha256']
    res=trial(registry(cid,{'notes':'Nature confirms D0'}),False)
    runs['invalid note '+cid]=res
runs['no registered identifier']=trial(registry(G[0]['claim_id']),True)
runs['comment only']=trial(at(reg),True,'\n'.join('-- '+line for line in doc.splitlines()))
assert S==runs['comment only']['output_sha256']
runs['no metadata']=trial(at(reg),False,doc.replace('s41567-026-03317-0',''))
runs['no AF inputs']=smoke('vp_vnext_quantum_metric_extension_passport.py',{},True)
am='04_CERTIFICATES/data/ghp_rieffel_connes_assumptions.csv'
table=list(csv.DictReader(io.StringIO(at(am).decode('utf-8-sig'))))
def global_assumptions(rows):
    st=io.StringIO(newline='');w=csv.DictWriter(st,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return smoke('vp_smooth_manifold_formalism_passport.py',{am:st.getvalue().encode()},
                 any(r['assumption_id']=='RIEFFEL-LIPNORM' for r in rows))
runs['base assumption list']=global_assumptions(table)
runs['dropped assumption']=global_assumptions([r for r in table if r['assumption_id']!='RIEFFEL-LIPNORM'])
runs['extra false claim']=global_assumptions([{**r,'failure_mode':'finite Cauchy proves smooth manifold'} if r['assumption_id']=='RIEFFEL-LIPNORM' else r for r in table])
assert runs['extra false claim']==runs['base assumption list']
# A mirror, a symplectic form and even a Hamiltonian flow need not preserve p=q.
J=s.Matrix([[0,1],[-1,0]]);mirror=s.Matrix([[0,1],[1,0]])
t=s.Symbol('t',real=True);B=s.Matrix([[1,t],[0,1]])
e=s.ones(2,1)
assert J**2==-s.eye(2) and mirror**2==s.eye(2) and mirror*e==e
assert B.T*J*B==J and B.diff(t)==J*s.diag(0,1)*B
assert mirror*B*e-B*e==s.Matrix([-t,t])
# A lift preserving the very same constraint for every differentiable vector field.
q=s.Matrix(s.symbols('q0:3'));p=s.Matrix(s.symbols('p0:3'))
V=s.Matrix([s.Function('v'+str(i))(*q) for i in range(3)])
H=(p-q).dot(V)
qdot=s.Matrix([H.diff(a) for a in p])
pdot=-s.Matrix([H.diff(a) for a in q])
assert qdot==V and (pdot-qdot+V.jacobian(q).T*(p-q)).expand()==s.zeros(3,1)
assert pdot.subs(dict(zip(p,q)))==V
J6=s.zeros(6);J6[:3,3:]=s.eye(3);J6[3:,:3]=-s.eye(3)
d=s.eye(3).col_join(s.eye(3))
assert d.T*J6*d==s.zeros(3)
# phi-3/2 < 3/25 follows by squaring 2*(3/2+3/25)-1>sqrt(5).
r=s.Rational(3,25)
assert (2*(s.Rational(3,2)+r)-1)**2>5 and r**40/(1-r)<s.Rational(1,10)**30
print(json.dumps(runs,indent=2,ensure_ascii=False))
print('Mirror shear counterexample, arbitrary 3-field lift, restricted form zero, 3/25 majorant: OK')


# Manual reading of the actual scripts, not automatic inference from file names.
catalogue={
'PHI-CSTAR-PASSPORT':('Метаданные','Наличие конечного следа в реестре, статус и термины в примечании. Поиск запрещённых заявлений.','Сформулировать внешнюю теорему для конкретной системы подстановки, проверить свободность и соответствие следов.'),
'NEUTRINO-MASS-PASSPORT':('Вычисление','Квадрат заданной поправки в ℚ(φ) с внешней энергией электрона даёт 0,0880988 эВ.','Указать, какая комбинация масс измеряется, и независимо вывести отображение модели на неё.'),
'SMOOTH-MANIFOLD-PASSPORT':('Метаданные','Две строки внешних условий и проверка ограничивающей формулировки.','Доказать сходимость в выбранной метрике и отдельно выполнить реконструкцию.'),
'PHASON-WZ-CPL-PASSPORT':('Синтетическое сравнение','Два набора параметров меняют CPL и не меняют внутреннее отношение. Проверены запрещённые аргументы.','Нужны отображение на наблюдаемую величину и сравнение с данными при фиксированных параметрах.'),
'SMOOTH-MANIFOLD-INTERNAL-LIMIT':('Вычисление','Тождество для δ и рациональная оценка хвоста при r=3/25. Проверка регистрации внешних предпосылок.','Обосновать ту же оценку на разностях конкретных метрических пространств.'),
'CONSTRAINED-HAMILTONIAN-EMBEDDING-PASSPORT':('Текст и статус','Метаданные, слова в модуле Lean и статус основной записи.','Проверить сохранение выбранной связи у конкретного потока и получить его редукцию.'),
'NONRECIPROCAL-ACTIVE-DYNAMICS-FORMALISM-BRIDGE':('Текст и статус','Общий Python-тест. Точный тип указанной теоремы Lean утверждает J² = −I.','Выписать векторное поле и доказать его касательность к множеству связи.'),
'FESHBACH-CONSTRAINT-SUBMANIFOLD-BRIDGE':('Текст и статус','Общий Python-тест. В Lean проверяются размерность 3 и ложность отождествления архива со вспомогательными переменными.','Доказать соответствие редуцированного оператора и операторной формулы с устранённым сектором на одной области.'),
'FLOQUET-NONRECIPROCAL-DYNAMICS-BRIDGE':('Текст и статус','Общий Python-тест. Та же ссылка на J² = −I.','Предъявить периодическую эволюцию и доказать равенство оператора за период требуемому такту.'),
'EXTERNAL-DIXMIER-WODZICKI-PASSPORT':('Реестр','Сверены ссылки и ограничения внешней теоремы в совместных таблицах.','Проверить условия на классе операторов, нормировку следа и связь с конечной суммой.'),
'ADLER-WEISS-WILLIAMS-PASSPORT':('Реестр','Общая проверка внешних ссылок и типов полей.','Построить требуемое разбиение и кодирование на геометрическом носителе с учётом границы.'),
'SMOOTH-QUANTUM-METRIC-PASSPORT':('Вычисление','Конкретные вложения при четырёх переходах и разделяемые состояния с бесконечным расстоянием.','Устранить нескалярное ядро на том же носителе и проверить условие компактности шара.'),
'FINITE-SPECTRAL-TRIPLE-REPRESENTATION-PASSPORT':('Реестр','Общая проверка ссылок на недостающий вход.','Задать представление алгебры и доказать связь с физическими полями.'),
'HYPERCHARGE-FLOW-ORIGIN-PASSPORT':('Реестр','Общая проверка ссылки на представление и преобразование токов в заряд.','Предъявить независимый прибор или вывести карту зарядов до выбора ответа.'),
'VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT':('Фиксированные значения','Проверка трёх локально заданных словарей. При полном отсутствии файлов башни сохраняется PASS.','Загрузить фактические объекты и проверить условия метрического перехода именно на них.'),
'SMOOTH-MANIFOLD-FORMALISM-PASSPORT':('Метаданные','Состав таблицы, четыре обязательных имени и непустые описания отказа.','Проверить смысл условий, затем доказать их на выбранной последовательности и предельном объекте.'),
'COMPOSITION-REAL-QUOTIENT-EQUIVALENCE':('Вычисление','Общее восьмимерное подпространство и 64 пары базисных операторов, фиксированные два кубита.','Для физического вывода отдельно определить допустимые независимые подготовки и общую комплексную структуру.')}
records=[]
for r in F:
    cid=r['claim_id'];kind,test,gap=catalogue[cid[3:-4]]
    cert='04_CERTIFICATES/'+r['python_cert']
    records.append(dict(claim_id=cid,mode=kind,observed=test,next_test=gap,source=url+cert,
                        sha256=hashlib.sha256(at(cert)).hexdigest(),registry=url+reg+'#L'+str(2+A.index(r))))
assert len(records)==len(catalogue)
with (E/'formal-passports.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print('PASS records',len(records))
