// ПР 12, вариант 23: множество Мандельброта с ловушкой орбиты (orbit trap).
// Файл подключается к стенду index.html после основного <script>.
// Числа варианта собраны в объекте V23; из него строится текст ядер
// для обоих редакторов стенда (JavaScript для CPU и WGSL для GPU).

const V23 = {
  number: 23,
  mode: 'Mandelbrot + orbit trap',
  width: 1920,
  height: 1080,
  zoom: 1.35,        // видимая полувысота по Im = 1/zoom
  offsetX: -0.74,    // центр кадра, Re
  offsetY: 0.08,     // центр кадра, Im
  maxIter: 220,      // предел итераций
  trapScale: 30,     // крутизна ловушки: trap = exp(-trapScale * dmin)
  bailout: 4.0,      // уход: |z|^2 > 4
};

// Литерал f32 для WGSL должен содержать точку.
function f32lit(v) {
  const s = String(v);
  return /[.eE]/.test(s) ? s : s + '.0';
}

// Тело CPU-ядра. diag = true: вместо цвета в канал R пишется число
// итераций (i / 255), чтобы сравнить CPU и GPU точно, без палитры.
function cpuKernel(p = V23, diag = false) {
  const tail = diag
    ? `return rgba(i / 255.0, 0.0, 0.0, 1.0);   // диагностика: R = i`
    : `const trap = Math.exp(-TRAP_SCALE * dmin);   // 1 у ловушки, 0 далеко от неё
if (i >= MAX_ITER) {                         // точка множества: цвет только по ловушке
  const c = palette(0.15 + 0.5 * trap);
  const v = 0.3 + 0.7 * trap;
  return rgba(c[0] * v, c[1] * v, c[2] * v, 1.0);
}
const mu = i + 1.0 - Math.log2(0.5 * Math.log2(r2));   // гладкий счётчик
const s = Math.log(mu + 1.0) / Math.log(MAX_ITER + 1.0);
const c = palette(s);
const v = (0.35 + 0.65 * trap) * smoothstep(0.0, 0.5, s);
return rgba(c[0] * v, c[1] * v, c[2] * v, 1.0);`;
  return `// Вариант ${p.number}: Мандельброт + ловушка орбиты в точке 0${diag ? ' (диагностика)' : ''}
const ZOOM = ${p.zoom}, OFF_X = ${p.offsetX}, OFF_Y = ${p.offsetY};
const MAX_ITER = ${p.maxIter}, BAILOUT = ${p.bailout}, TRAP_SCALE = ${p.trapScale};
const aspect = width / height;
const pr = cx * aspect / ZOOM + OFF_X;    // c = pr + i*pi, ось Im вверх
const pi = -cy / ZOOM + OFF_Y;
let zx = pr, zy = pi;                     // z1 = c, так как z0 = 0
let r2 = zx * zx + zy * zy;
let dmin = 1.0e9;                         // min |z_n|^2 по орбите
let i = 1;
while (i < MAX_ITER && r2 <= BAILOUT) {
  dmin = Math.min(dmin, r2);
  const t = zx * zx - zy * zy + pr;       // z = z^2 + c
  zy = 2.0 * zx * zy + pi;
  zx = t;
  r2 = zx * zx + zy * zy;
  i++;
}
${tail}`;
}

// Тело GPU-ядра на WGSL. Шаблон стенда (studentKernel) уже объявил
// x, y, uvx, uvy, cx, cy и даёт доступ к params.width/height.
function gpuKernel(p = V23, diag = false) {
  const tail = diag
    ? `return rgba(f32(i) / 255.0, 0.0, 0.0, 1.0);   // диагностика: R = i`
    : `let trap = exp(-TRAP_SCALE * dmin);
if (i >= MAX_ITER) {
  let c = palette(0.15 + 0.5 * trap);
  let v = 0.3 + 0.7 * trap;
  return rgba(c.x * v, c.y * v, c.z * v, 1.0);
}
let mu = f32(i) + 1.0 - log2(0.5 * log2(r2));
let s = log(mu + 1.0) / log(f32(MAX_ITER) + 1.0);
let c = palette(s);
let v = (0.35 + 0.65 * trap) * smoothstep1(0.0, 0.5, s);
return rgba(c.x * v, c.y * v, c.z * v, 1.0);`;
  return `// Вариант ${p.number}: Мандельброт + ловушка орбиты в точке 0${diag ? ' (диагностика)' : ''}
let ZOOM = ${f32lit(p.zoom)};
let OFF = vec2<f32>(${f32lit(p.offsetX)}, ${f32lit(p.offsetY)});
let MAX_ITER = ${p.maxIter}i;
let BAILOUT = ${f32lit(p.bailout)};
let TRAP_SCALE = ${f32lit(p.trapScale)};
let aspect = f32(params.width) / f32(params.height);
let pr = cx * aspect / ZOOM + OFF.x;
let pi = -cy / ZOOM + OFF.y;
var zx = pr;
var zy = pi;
var r2 = zx * zx + zy * zy;
var dmin = 1.0e9;
var i = 1i;
loop {
  if (i >= MAX_ITER || r2 > BAILOUT) { break; }
  dmin = min(dmin, r2);
  let t = zx * zx - zy * zy + pr;
  zy = 2.0 * zx * zy + pi;
  zx = t;
  r2 = zx * zx + zy * zy;
  i = i + 1i;
}
${tail}`;
}

// Выставить разрешение и заполнить оба редактора кодом варианта.
function applyVariant(p = V23, opts = {}) {
  const w = opts.width || p.width;
  const h = opts.height || p.height;
  resolutionWidthEl.value = String(w);
  resolutionHeightEl.value = String(h);
  if (sourcePixels) applyRequestedResolutionToCurrentSource();
  else prepareInitialSource();
  cpuCodeEl.value = cpuKernel(p, !!opts.diag);
  gpuCodeEl.value = gpuKernel(p, !!opts.diag);
  log(`Вариант ${p.number}: ${p.mode}, ${w} × ${h}, zoom = ${p.zoom}, центр (${p.offsetX}; ${p.offsetY}), ` +
      `maxIter = ${p.maxIter}, trapScale = ${p.trapScale}${opts.diag ? ', диагностика (R = i)' : ''}.`);
}

// Один прогон «Запустить CPU + GPU» и метрики со страницы (для bench.py).
async function runVariant(opts = {}) {
  applyVariant(V23, opts);
  await runBoth();
  const a = lastCpuPixels, b = lastGpuPixels;
  const n = a.length / 4;
  let d1 = 0, d16 = 0, d64 = 0;
  for (let k = 0; k < a.length; k += 4) {
    const d = Math.max(Math.abs(a[k] - b[k]), Math.abs(a[k + 1] - b[k + 1]), Math.abs(a[k + 2] - b[k + 2]));
    if (d > 0) d1++;
    if (d > 16) d16++;
    if (d > 64) d64++;
  }
  return {
    width: sourceWidth, height: sourceHeight, diag: !!opts.diag,
    cpuMs: parseFloat(cpuTimeEl.dataset.value), gpuMs: parseFloat(gpuTimeEl.dataset.value),
    speedup: speedupEl.textContent, meanDiff: meanDiffEl.textContent, maxDiff: maxDiffEl.textContent,
    diffPct: 100 * d1 / n, diff16Pct: 100 * d16 / n, diff64Pct: 100 * d64 / n,
  };
}

// Кнопка «Вариант 23» рядом с кнопкой «Запустить CPU + GPU».
(function addVariantButton() {
  const btn = document.createElement('button');
  btn.id = 'variantBtn';
  btn.className = 'btn-primary';
  btn.textContent = `Вариант ${V23.number}`;
  btn.addEventListener('click', () => applyVariant());
  document.getElementById('bothBtn').after(btn);
})();
