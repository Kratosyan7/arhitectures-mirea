"""Чистое время выполнения шейдера на GPU (без пересылки буферов).

Стенд меряет GPU от queue.submit до mapAsync, т.е. вместе с копированием.
Здесь отдельно создаётся устройство с возможностью 'timestamp-query':
GPU сам записывает метки времени в начале и в конце compute-прохода.
Шейдер собирается той же функцией стенда buildShader() из ядра
варианта 23 (gpuKernel), для сравнения — из пустого ядра.
Проверка вторым способом: K проходов в одной команде, время одного
прохода = (T(K=21) - T(K=1)) / 20 по часам JavaScript.
"""
import json

from cdp import Tab

RES = [(640, 360), (1280, 720), (1920, 1080), (2560, 1440), (3840, 2160), (7680, 4320)]
JS = r"""(async () => {
  const W = %d, H = %d;
  const adapter = await navigator.gpu.requestAdapter();
  const dev = await adapter.requestDevice({requiredFeatures: ['timestamp-query']});
  const n = W * H, size = n * 4;
  const inp = dev.createBuffer({size, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST});
  const out = dev.createBuffer({size, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC});
  const uni = dev.createBuffer({size: 16, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST});
  dev.queue.writeBuffer(uni, 0, new Uint32Array([W, H, 0, 0]));
  const qs = dev.createQuerySet({type: 'timestamp', count: 2});
  const qbuf = dev.createBuffer({size: 16, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC});
  const qread = dev.createBuffer({size: 16, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ});
  const make = (body) => {
    const mod = dev.createShaderModule({code: buildShader(body)});
    // явная раскладка, как в стенде: при layout 'auto' неиспользуемый
    // входной буфер выпал бы из раскладки и группа привязок стала бы ошибочной
    const bgl = dev.createBindGroupLayout({entries: [
      {binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'read-only-storage'}},
      {binding: 1, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'storage'}},
      {binding: 2, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'uniform'}}]});
    const pipe = dev.createComputePipeline({layout: dev.createPipelineLayout({bindGroupLayouts: [bgl]}),
                                            compute: {module: mod, entryPoint: 'main'}});
    const bg = dev.createBindGroup({layout: bgl, entries: [
      {binding: 0, resource: {buffer: inp}}, {binding: 1, resource: {buffer: out}},
      {binding: 2, resource: {buffer: uni}}]});
    return {pipe, bg};
  };
  const pass = (enc, k, ts) => {
    const p = enc.beginComputePass(ts ? {timestampWrites: {querySet: qs, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1}} : {});
    p.setPipeline(k.pipe); p.setBindGroup(0, k.bg);
    p.dispatchWorkgroups(Math.ceil(W / 16), Math.ceil(H / 16)); p.end();
  };
  const tsRun = async (k) => {
    const enc = dev.createCommandEncoder();
    pass(enc, k, true);
    enc.resolveQuerySet(qs, 0, 2, qbuf, 0);
    enc.copyBufferToBuffer(qbuf, 0, qread, 0, 16);
    dev.queue.submit([enc.finish()]);
    await qread.mapAsync(GPUMapMode.READ);
    const t = new BigUint64Array(qread.getMappedRange().slice(0));
    qread.unmap();
    return Number(t[1] - t[0]) / 1e6;   // нс -> мс
  };
  const wallRun = async (k, reps) => {
    const enc = dev.createCommandEncoder();
    for (let r = 0; r < reps; r++) pass(enc, k, false);
    const t0 = performance.now();
    dev.queue.submit([enc.finish()]);
    await dev.queue.onSubmittedWorkDone();
    return performance.now() - t0;
  };
  const med = (a) => { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
  dev.pushErrorScope('validation');
  const res = {};
  for (const [name, body] of [['kernel', gpuKernel(V23)], ['empty', 'return rgba(0.0, 0.0, 0.0, 1.0);']]) {
    const k = make(body);
    await wallRun(k, 3);
    const ts = []; for (let r = 0; r < 15; r++) ts.push(await tsRun(k));
    const one = [], many = [];
    for (let r = 0; r < 7; r++) { one.push(await wallRun(k, 1)); many.push(await wallRun(k, 21)); }
    res[name] = {ts_med: med(ts.slice(3)), ts_min: Math.min(...ts.slice(3)), ts: ts,
                 slope: (med(many) - med(one)) / 20, one_med: med(one), many_med: med(many)};
  }
  const err = await dev.popErrorScope();
  if (err) throw new Error('WebGPU validation: ' + err.message);
  [inp, out, uni, qbuf, qread].forEach((b) => b.destroy());
  dev.destroy();
  return res;
})()"""

tab = Tab()
tab.goto('http://localhost:8823/index.html', wait=2.0)
rows = []
for w, h in RES:
    r = tab.eval(JS % (w, h))
    k, e = r['kernel'], r['empty']
    rows.append({'width': w, 'height': h, **{f'kernel_{a}': b for a, b in k.items()},
                 **{f'empty_{a}': b for a, b in e.items()}})
    print(f'{w}x{h}: ядро варианта: метки {k["ts_med"]:7.3f} ms, по 21 проходу {k["slope"]:7.3f} ms | '
          f'пустое ядро: метки {e["ts_med"]:6.3f} ms, по 21 проходу {e["slope"]:6.3f} ms', flush=True)
json.dump(rows, open('results_kernel_time.json', 'w'), indent=1)
tab.close()
