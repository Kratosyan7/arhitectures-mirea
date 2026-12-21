"""Сводка по нескольким запускам main.py: среднее время и метрики по логам logs/var23_run*.txt.

Запуск из папки pr11: python -m src.summarize_runs
Для каждого запуска берётся медиана из 5 замеров (её печатает main.py), затем
времена усредняются по запускам; в скобках – разброс ускорения между запусками.
WALL – полное время mpiexec вместе с запуском процессов.
"""
import re, statistics as st, glob
runs=sorted(glob.glob('logs/var23_run*.txt'))
T1=[];omp={2:[],4:[],6:[]};mpi={2:[],4:[],6:[]};wall={2:[],4:[],6:[]};S={('o',p):[] for p in (2,4,6)};S.update({('m',p):[] for p in (2,4,6)})
for f in runs:
    s=open(f).read()
    t1=float(re.search(r'Время выполнения: ([\d.]+)',s).group(1)); T1.append(t1)
    ts=[float(x) for x in re.findall(r'  Время: ([\d.]+)s',s)]
    ws=[float(x) for x in re.findall(r'Полное время mpiexec \(с запуском процессов\): ([\d.]+)s',s)]
    for i,p in enumerate((2,4,6)):
        omp[p].append(ts[i]); mpi[p].append(ts[3+i]); wall[p].append(ws[i])
        S[('o',p)].append(t1/ts[i]); S[('m',p)].append(t1/ts[3+i])
t1=st.mean(T1); print('T1 mean %.3f sd %.3f'%(t1,st.stdev(T1)), T1)
for name,d,key in (('OMP',omp,'o'),('MPI',mpi,'m'),('WALL',wall,None)):
    for p in (2,4,6):
        tp=st.mean(d[p]); s=t1/tp; e=s/p; o=p*tp-t1; c=p*tp; a=(1/s-1/p)/(1-1/p)
        rng='' if key is None else ' (%.2f–%.2f)'%(min(S[(key,p)]),max(S[(key,p)]))
        print(f'{name} p={p} Tp={tp:.3f} S={s:.2f}{rng} E={e*100:.1f} O={o:.3f} C={c:.3f} a={a*100:.1f}  raw={d[p]}')
