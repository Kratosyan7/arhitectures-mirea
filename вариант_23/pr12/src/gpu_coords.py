"""Достаём из GPU точные значения c = pr + i*pi (float32), которые шейдер
варианта 23 вычисляет для каждого пикселя 1920x1080: ядро пишет биты
bitcast<u32>(pr) (затем pi) в четыре байта RGBA. Результат — gpu_c_1920x1080.npz;
по нему fp_check.py проверяет, как именно GPU округляет координаты."""
import base64

import numpy as np

from cdp import Tab

BODY = """let ZOOM = 1.35;
let OFF = vec2<f32>(-0.74, 0.08);
let aspect = f32(params.width) / f32(params.height);
let pr = cx * aspect / ZOOM + OFF.x;
let pi = -cy / ZOOM + OFF.y;
let b = bitcast<u32>(%s);
return rgba(f32(b & 0xffu) / 255.0, f32((b >> 8u) & 0xffu) / 255.0,
            f32((b >> 16u) & 0xffu) / 255.0, f32(b >> 24u) / 255.0);"""

JS = """(async () => {
  applyVariant(V23, {width: 1920, height: 1080});
  gpuCodeEl.value = `%s`;
  const r = await processGpu(sourcePixels, sourceWidth, sourceHeight);
  const u8 = new Uint8Array(r.output.buffer);
  let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  return btoa(s);
})()"""

tab = Tab()
tab.goto('http://localhost:8823/index.html', wait=2.0)
out = {}
for name in ('pr', 'pi'):
    raw = base64.b64decode(tab.eval(JS % (BODY % name)))
    out[name] = np.frombuffer(raw, np.uint8).copy().view('<u4').view(np.float32).reshape(1080, 1920)
    print(name, 'min', out[name].min(), 'max', out[name].max())
np.savez_compressed('gpu_c_1920x1080.npz', **out)
tab.close()
