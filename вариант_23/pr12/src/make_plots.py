"""Сводная таблица и графики по results.json, results_gpu_only.json,
results_kernel_time.json; карта отличий кадров CPU и GPU."""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

BLUE, ORANGE, GREEN = '#2a78d6', '#eb6834', '#3a9a5b'
INK, INK2, GRID = '#0b0b0b', '#52514e', '#e4e3df'

rows = json.load(open('results.json', encoding='utf-8'))['rows']
gonly = json.load(open('results_gpu_only.json'))
kt = json.load(open('results_kernel_time.json'))
lab = [f'{r["width"]}×{r["height"]}' for r in rows]
mp = [r['mpix'] for r in rows]

print(f'{"Разрешение":>11} {"Мпикс":>6} {"CPU, мс":>9} {"GPU, мс":>8} {"Ускор.":>7} {"Mean":>6} {"Max":>4} {"Отл.пикс,%":>10}')
for r, l in zip(rows, lab):
    print(f'{l:>11} {r["mpix"]:6.2f} {r["cpu_med"]:9.1f} {r["gpu_med"]:8.1f} {r["speedup_med"]:6.1f}x '
          f'{r["meanDiff"]:>6} {r["maxDiff"]:>4} {r["diffPct"]:10.3f}')
print()
print(f'{"Разрешение":>11} {"CPU мс/Мп":>9} {"GPU стенд":>9} {"пустое":>7} {"шейдер":>7} {"CPU/шейдер":>10}')
for r, g, k, l in zip(rows, gonly, kt, lab):
    print(f'{l:>11} {r["cpu_med"] / r["mpix"]:9.0f} {g["median"]:9.1f} {g["empty_median"]:7.1f} '
          f'{k["kernel_ts_med"]:7.3f} {r["cpu_med"] / k["kernel_ts_med"]:9.0f}x')

r2 = json.load(open('results_run2.json', encoding='utf-8'))['rows']
print()
print('Повторный прогон (results_run2.json):')
for r, l in zip(r2, lab):
    print(f'{l:>11} CPU {r["cpu_med"]:8.1f} мс  GPU {r["gpu_med"]:6.1f} мс  ускорение {r["speedup_med"]:5.1f}x')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': INK2,
                     'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2})


def style(ax):
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
for a in (a1, a2):
    style(a)
cpu = [r['cpu_med'] for r in rows]
gpu = [r['gpu_med'] for r in rows]
a1.loglog(mp, cpu, '-o', color=BLUE, lw=2, ms=6, label='CPU (JavaScript, 1 поток)')
a1.loglog(mp, gpu, '-s', color=ORANGE, lw=2, ms=6, label='GPU (WebGPU, RTX 3060)')
for y in (cpu[-1], gpu[-1]):
    a1.annotate(f'{y:.0f} мс', (mp[-1], y), textcoords='offset points', xytext=(-6, 8), ha='right', color=INK)
a1.set_xticks(mp)
a1.set_xticklabels(lab, rotation=30, ha='right', fontsize=8)
a1.minorticks_off()
a1.set_ylabel('Время, мс (медиана)')
a1.set_title('Время генерации кадра (стенд)', color=INK)
a1.legend(frameon=False, loc='upper left')
sp = [r['speedup_med'] for r in rows]
bars = a2.bar(range(len(sp)), sp, color=BLUE, width=0.6)
for b, v in zip(bars, sp):
    a2.text(b.get_x() + b.get_width() / 2, v + 0.8, f'{v:.0f}×', ha='center', color=INK, fontsize=9)
a2.set_xticks(range(len(sp)))
a2.set_xticklabels(lab, rotation=30, ha='right', fontsize=8)
a2.set_ylabel('CPU / GPU, раз')
a2.set_title('Ускорение по метрике стенда', color=INK)
fig.tight_layout()
fig.savefig('../img/bench_plot.png', dpi=150)

fig, ax = plt.subplots(figsize=(8.5, 4.4))
style(ax)
ax.loglog(mp, [g['median'] for g in gonly], '-s', color=ORANGE, lw=2, ms=6, label='GPU-канал стенда, ядро варианта')
ax.loglog(mp, [g['empty_median'] for g in gonly], '--^', color=INK2, lw=1.6, ms=6, label='GPU-канал стенда, пустое ядро')
ax.loglog(mp, [k['kernel_ts_med'] for k in kt], '-o', color=GREEN, lw=2, ms=6, label='только шейдер (timestamp-query)')
ax.set_xticks(mp)
ax.set_xticklabels(lab, rotation=30, ha='right', fontsize=8)
ax.minorticks_off()
ax.set_ylabel('Время, мс (медиана)')
ax.set_title('Из чего складывается время GPU', color=INK)
ax.legend(frameon=False, loc='upper left')
fig.tight_layout()
fig.savefig('../img/bench_gpu_only.png', dpi=150)

cpu_img = np.asarray(Image.open('../img/v23_cpu_1920x1080.png')).astype(int)
gpu_img = np.asarray(Image.open('../img/v23_gpu_1920x1080.png')).astype(int)
diff = np.abs(cpu_img - gpu_img).max(axis=2)
vis = np.full(diff.shape + (3,), 255, np.uint8)
vis[(diff >= 1) & (diff <= 16)] = (120, 160, 230)   # слабое отличие — голубой
vis[diff > 16] = (200, 30, 30)                      # сильное — красный
Image.fromarray(vis).save('../img/diff_1920x1080.png')
print('saved ../img/bench_plot.png ../img/bench_gpu_only.png ../img/diff_1920x1080.png')
