"""Замеры стенда WebGPU для ПР 12, вариант 23 (Мандельброт + orbit trap).

Перед запуском:
  python3 start_server.py 8823 --no-browser
  taskset -c 12-14 google-chrome --headless=new --remote-debugging-port=9323 \
      --enable-unsafe-webgpu --enable-features=Vulkan --use-angle=vulkan \
      --ignore-gpu-blocklist --user-data-dir=<временный каталог> about:blank

Для каждого разрешения функция runVariant (variant23.js) нажимает
«Запустить CPU + GPU» несколько раз. Первый прогон — прогрев, в таблицу
идут медианы остальных. python bench.py results_run2 — повторный
прогон только для таблицы времени. В основном прогоне сохраняются полные кадры 1920x1080:
обычные (цвет) и диагностические (R = число итераций).
"""
import base64
import json
import statistics
import sys
import time

import numpy as np
from PIL import Image

from cdp import Tab

URL = 'http://localhost:8823/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'results'
PLAN = [(640, 360, 6), (1280, 720, 6), (1920, 1080, 6),
        (2560, 1440, 4), (3840, 2160, 4), (7680, 4320, 3)]
IMG = '../img'

ENV_JS = """(async () => {
  const a = await navigator.gpu.requestAdapter();
  const gl = document.createElement('canvas').getContext('webgl');
  const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
  return { vendor: a.info.vendor, architecture: a.info.architecture,
           renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null,
           ua: navigator.userAgent, cores: navigator.hardwareConcurrency };
})()"""

FRAMES_JS = """(() => {
  const enc = (u8) => { let s = ''; const CH = 0x8000;
    for (let i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
    return btoa(s); };
  return { w: sourceWidth, h: sourceHeight,
           cpu: enc(new Uint8Array(lastCpuPixels.buffer)), gpu: enc(new Uint8Array(lastGpuPixels.buffer)) };
})()"""


def frames(tab):
    d = tab.eval(FRAMES_JS)
    w, h = d['w'], d['h']
    cpu = np.frombuffer(base64.b64decode(d['cpu']), np.uint8).reshape(h, w, 4)
    gpu = np.frombuffer(base64.b64decode(d['gpu']), np.uint8).reshape(h, w, 4)
    return w, h, cpu, gpu


def line(tag, r):
    return (f'{tag}: cpu={r["cpuMs"]:.1f} ms gpu={r["gpuMs"]:.2f} ms speedup={r["speedup"]} '
            f'mean={r["meanDiff"]} max={r["maxDiff"]} diffpx={r["diffPct"]:.3f}%')


def main():
    tab = Tab()
    tab.set_viewport(1400, 1000)
    tab.goto(URL, wait=2.0)
    env = tab.eval(ENV_JS)
    print('adapter:', env, flush=True)

    rows = []
    for w, h, reps in PLAN:
        runs = []
        for k in range(reps):
            r = tab.eval(f'runVariant({{width: {w}, height: {h}}})')
            runs.append(r)
            print(line(f'{w}x{h} run {k}', r), flush=True)
        warm = runs[1:]
        row = {
            'width': w, 'height': h, 'mpix': w * h / 1e6, 'reps': reps,
            'cpu_cold': runs[0]['cpuMs'], 'gpu_cold': runs[0]['gpuMs'],
            'cpu_med': statistics.median(x['cpuMs'] for x in warm),
            'gpu_med': statistics.median(x['gpuMs'] for x in warm),
            'gpu_min': min(x['gpuMs'] for x in warm),
            'meanDiff': runs[-1]['meanDiff'], 'maxDiff': runs[-1]['maxDiff'],
            'diffPct': runs[-1]['diffPct'], 'diff16Pct': runs[-1]['diff16Pct'],
            'diff64Pct': runs[-1]['diff64Pct'], 'runs': runs,
        }
        row['speedup_med'] = row['cpu_med'] / row['gpu_med']
        rows.append(row)
    if OUT != 'results':          # повторный прогон: только таблица времени
        json.dump({'env': env, 'rows': rows, 'date': time.strftime('%Y-%m-%d %H:%M:%S')},
                  open(f'{OUT}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        tab.close()
        return

    # Разрешение варианта: скриншот страницы и полные кадры.
    r = tab.eval('runVariant({width: 1920, height: 1080})')
    print(line('final 1920x1080', r), flush=True)
    tab.screenshot(f'{IMG}/page_variant.png')
    w, h, cpu, gpu = frames(tab)
    Image.fromarray(cpu[..., :3]).save(f'{IMG}/v23_cpu_{w}x{h}.png')
    Image.fromarray(gpu[..., :3]).save(f'{IMG}/v23_gpu_{w}x{h}.png')
    diff = np.abs(cpu[..., :3].astype(int) - gpu[..., :3].astype(int)).max(axis=2)
    hist = {'0': int((diff == 0).sum()), '1': int((diff == 1).sum()),
            '2-16': int(((diff >= 2) & (diff <= 16)).sum()),
            '17-64': int(((diff > 16) & (diff <= 64)).sum()), '>64': int((diff > 64).sum())}
    print('гистограмма |CPU-GPU| (макс. по RGB), пикселей:', hist, flush=True)

    # Диагностический режим: R = число итераций (CPU и GPU).
    d = tab.eval('runVariant({width: 1920, height: 1080, diag: true})')
    print(line('diag 1920x1080', d), flush=True)
    _, _, cd, gd = frames(tab)
    np.savez_compressed('iters_1920x1080.npz', cpu=cd[..., 0], gpu=gd[..., 0])
    ic, ig = cd[..., 0].astype(int), gd[..., 0].astype(int)
    print(f'итерации: различаются у {100 * (ic != ig).mean():.3f} % пикселей, '
          f'среднее CPU {ic.mean():.2f}, GPU {ig.mean():.2f}', flush=True)

    with open(f'{OUT}.json', 'w', encoding='utf-8') as f:
        json.dump({'env': env, 'rows': rows, 'final': r, 'diag': d, 'hist': hist,
                   'console': tab.console, 'date': time.strftime('%Y-%m-%d %H:%M:%S')},
                  f, ensure_ascii=False, indent=1)
    tab.close()


if __name__ == '__main__':
    main()
