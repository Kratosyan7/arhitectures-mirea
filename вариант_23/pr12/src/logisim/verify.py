"""Проверка pr12_v23.circ: движок Logisim 2.7.1 против модели fixed.py.

1) logitool.js run — схема simt4 тактируется по шагам, после каждого такта
   все выходы (ZX, ZY, N, ESC, DMIN четырёх линий, STEP, ESCMASK, halt)
   сравниваются с трассой fixed.simulate();
2) java -jar logisim.jar pr12_v23.circ -tty table — штатный консольный режим:
   Logisim сам тактирует схему до halt = 1; последняя строка сравнивается
   с итогом модели.
"""
import os
import subprocess
import sys

import fixed

HERE = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.join(HERE, '..', '..', '..', '..', '.tools', 'logisim', 'logisim.jar')
JJS = ['jjs', '-J-Djava.awt.headless=true', '-cp', JAR, os.path.join(HERE, 'logitool.js'), '--']
CIRC = os.path.join(HERE, 'pr12_v23.circ')
OUTS = [f'{n}{i}' for i in range(4) for n in ('ZX', 'ZY', 'N', 'ESC', 'DMIN')] + ['STEP', 'ESCMASK', 'halt']


def expected(step, lanes, escs, halt):
    row = {'STEP': step, 'halt': int(halt), 'ESCMASK': sum(int(e) << i for i, e in enumerate(escs))}
    for i, ((zx, zy, n, dm), e) in enumerate(zip(lanes, escs)):
        row.update({f'ZX{i}': zx & 0xFFFF, f'ZY{i}': zy & 0xFFFF, f'N{i}': n, f'ESC{i}': int(e), f'DMIN{i}': dm})
    return row


def parse(v):
    return int(v, 16) if v.startswith('0x') else int(v)


def main():
    trace = fixed.simulate()
    steps = ['tick', 'print 0'] + [x for k in range(1, len(trace)) for x in ('tick', 'tick', f'print {k}')]
    out = subprocess.run(JJS + ['run', CIRC, 'simt4', ';'.join(steps), ','.join(OUTS)],
                         capture_output=True, text=True, timeout=600).stdout
    got = []
    for line in out.splitlines():
        p = line.split()
        if len(p) == len(OUTS) + 1 and p[0].isdigit():
            got.append({kv.split('=')[0]: parse(kv.split('=')[1]) for kv in p[1:]})
    ok = len(got) == len(trace)
    print('Такт | STEP | N0 N1 N2 N3 | ESCMASK | halt | DMIN3    | совпало с моделью')
    for k, (step, lanes, escs) in enumerate(trace):
        exp = expected(step, lanes, escs, k == len(trace) - 1)
        g = got[k] if k < len(got) else {}
        same = g == exp
        ok &= same
        if k < 3 or k % 4 == 3 or k >= len(trace) - 2 or not same:
            print(f'{k:4d} | {g.get("STEP", "?"):4} | ' + ' '.join(f'{g.get(f"N{i}", "?"):2}' for i in range(4))
                  + f' | {g.get("ESCMASK", 0):04b}    | {g.get("halt", "?")}    | {g.get("DMIN3", 0):08x} | {"да" if same else "НЕТ"}')
    print(f'Пошаговая симуляция: {len(got)} тактов, все выходы совпали с моделью: {"ДА" if ok else "НЕТ"}')

    order = subprocess.run(JJS + ['pinorder', CIRC, 'simt4'], capture_output=True, text=True,
                           timeout=120).stdout.strip().split(',')
    tty = subprocess.run(['java', '-Djava.awt.headless=true', '-jar', JAR, CIRC, '-tty', 'table'],
                         capture_output=True, text=True, timeout=600)
    rows = [r.split('\t') for r in tty.stdout.strip().splitlines()]
    last = {name: int(v.replace(' ', ''), 2) for name, v in zip(order, rows[-1])}
    step, lanes, escs = trace[-1]
    exp = expected(step, lanes, escs, True)
    exp.pop('halt')
    same = last == exp
    print(f'-tty table: код выхода {tty.returncode}, строк {len(rows)}, последняя строка совпадает с моделью: '
          f'{"ДА" if same else "НЕТ"}')
    print('Итог по линиям (Q4.12 в схеме против double, как на CPU):')
    for i, ((x, y, _, _), (_, _, n, dm)) in enumerate(zip(fixed.PIXELS, lanes)):
        nd, dd = fixed.double_lane(x, y)
        st = 'ушла' if escs[i] else 'в множестве'
        print(f'  lane{i} ({x},{y}): N = {last[f"N{i}"]:2d} ({st}), DMIN = {last[f"DMIN{i}"]:08x} = '
              f'{dm / 2 ** 24:.4f}, trap = {fixed.trap(dm / 2 ** 24):.3f} | double: N = {nd:2d}, '
              f'dmin = {dd:.4f}, trap = {fixed.trap(dd):.3f}')
    return 0 if ok and same else 1


if __name__ == '__main__':
    sys.exit(main())
