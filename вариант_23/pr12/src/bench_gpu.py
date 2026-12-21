"""Только GPU-канал: 15 запусков processGpu подряд (первые 3 отбрасываются),
сначала с ядром варианта 23, потом с «пустым» ядром return rgba(0,0,0,1).
Пустое ядро ничего не считает, но передаёт те же буферы, поэтому его
время — это накладные расходы (загрузка, копирование, mapAsync)."""
import json
import statistics

from cdp import Tab

RES = [(640, 360), (1280, 720), (1920, 1080), (2560, 1440), (3840, 2160), (7680, 4320)]
JS = """(async () => {
  applyVariant(V23, {width: %d, height: %d});
  const series = async () => { const t = [];
    for (let k = 0; k < 15; k++) t.push((await processGpu(sourcePixels, sourceWidth, sourceHeight)).timeMs);
    return t.slice(3); };
  const kernel = await series();
  gpuCodeEl.value = 'return rgba(0.0, 0.0, 0.0, 1.0);';
  const empty = await series();
  return {kernel, empty};
})()"""

tab = Tab()
tab.goto('http://localhost:8823/index.html', wait=2.0)
out = []
for w, h in RES:
    r = tab.eval(JS % (w, h))
    row = {'width': w, 'height': h, 'median': statistics.median(r['kernel']), 'min': min(r['kernel']),
           'max': max(r['kernel']), 'empty_median': statistics.median(r['empty']),
           'empty_min': min(r['empty']), 'kernel': r['kernel'], 'empty': r['empty']}
    out.append(row)
    print(f'{w}x{h}: ядро варианта {row["median"]:6.1f} ms (min {row["min"]:6.1f}, max {row["max"]:6.1f}) | '
          f'пустое {row["empty_median"]:6.1f} ms (min {row["empty_min"]:6.1f}) | '
          f'разность медиан {row["median"] - row["empty_median"]:6.1f} ms', flush=True)
json.dump(out, open('results_gpu_only.json', 'w'), indent=1)
tab.close()
