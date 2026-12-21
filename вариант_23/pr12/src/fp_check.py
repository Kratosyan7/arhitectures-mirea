"""Откуда берутся расхождения CPU и GPU (вариант 23, 1920x1080).

Исходные данные (сохраняет bench.py и gpu_coords.py):
  iters_1920x1080.npz  — число итераций i каждого пикселя, снятое со стенда
                         в диагностическом режиме (R = i) для CPU и для GPU;
  gpu_c_1920x1080.npz  — точные float32-значения c = pr + i*pi из шейдера;
  ../img/v23_{cpu,gpu}_1920x1080.png — обычные цветные кадры.

Цикл варианта повторяется в numpy в четырёх арифметических моделях:
  f64      — double, как JavaScript;
  f32      — float32, каждая операция округляется отдельно, порядок как в тексте ядра;
  f32+fma  — float32, в цикле a*b+c слито в FMA (одно округление):
             t = fma(zx, zx, -(zy*zy)) + pr,  zy = fma(2*zx, zy, pi);
  gpu      — f32+fma и координаты, пересчитанные так, как их собрал драйвер:
             u = x * (1/(W-1)),  pr = fma(cx*aspect, 1/zoom, offX),
             pi = fma(v, -2/zoom, 1/zoom + offY)  (выражение переставлено).
"""
import numpy as np
from PIL import Image

W, H, MAXIT = 1920, 1080, 220
ZOOM, OX, OY = 1.35, -0.74, 0.08
f32, f64 = np.float32, np.float64


def fma(a, b, c):
    # произведение двух float32 точно помещается в float64 -> одно округление, как у FMA
    return (np.asarray(a, f64) * np.asarray(b, f64) + np.asarray(c, f64)).astype(f32)


def coords(mode):
    dt = f64 if mode == 'f64' else f32
    x, y = np.arange(W, dtype=dt), np.arange(H, dtype=dt)
    asp, z = dt(W) / dt(H), dt(ZOOM)
    if mode == 'gpu':
        u, v = x * (dt(1) / dt(W - 1)), y * (dt(1) / dt(H - 1))
        rz = dt(1) / z
        pr = fma((u * dt(2) - dt(1)) * asp, rz, dt(OX))
        pi = fma(v, dt(-2) * rz, rz + dt(OY))
    else:
        u, v = x / dt(W - 1), y / dt(H - 1)
        pr = (u * dt(2) - dt(1)) * asp / z + dt(OX)
        pi = -(v * dt(2) - dt(1)) / z + dt(OY)
    return np.broadcast_to(pr[None, :], (H, W)).astype(dt), np.broadcast_to(pi[:, None], (H, W)).astype(dt)


def iterate(mode, maxit=MAXIT):
    """Число итераций i (как в ядре: z1 = c, i = 1) и dmin = min |z_n|^2."""
    pr, pi = coords(mode)
    dt = pr.dtype.type
    pr, pi = pr.ravel(), pi.ravel()
    it = np.ones(pr.size, np.int32)
    dmin = np.full(pr.size, 1e9, dt)
    idx, zx, zy, cr, ci = np.arange(pr.size), pr.copy(), pi.copy(), pr.copy(), pi.copy()
    for _ in range(1, maxit):
        r2 = zx * zx + zy * zy
        keep = r2 <= 4
        idx, zx, zy, cr, ci, r2 = idx[keep], zx[keep], zy[keep], cr[keep], ci[keep], r2[keep]
        if idx.size == 0:
            break
        dmin[idx] = np.minimum(dmin[idx], r2)
        if mode in ('f32+fma', 'gpu'):
            zx, zy = fma(zx, zx, -(zy * zy)) + cr, fma(dt(2) * zx, zy, ci)
        else:
            zx, zy = zx * zx - zy * zy + cr, dt(2) * zx * zy + ci
        it[idx] += 1
    return it.reshape(H, W), dmin.reshape(H, W)


def main():
    d = np.load('iters_1920x1080.npz')
    cpu_i, gpu_i = d['cpu'].astype(int), d['gpu'].astype(int)
    g = np.load('gpu_c_1920x1080.npz')
    print('1) Координаты c: доля пикселей, где модель не совпала с float32 из шейдера')
    for m in ('f32', 'gpu'):
        pr, pi = coords(m)
        print(f'   модель {m:4s}: Re {100 * (pr != g["pr"]).mean():7.3f} %, Im {100 * (pi != g["pi"]).mean():7.3f} %')

    print('2) Число итераций: доля пикселей, где модель расходится с кадром стенда')
    res = {}
    for m in ('f64', 'f32', 'f32+fma', 'gpu'):
        it, dm = iterate(m)
        res[m] = (it, dm)
        print(f'   модель {m:8s}: от CPU (JS) {100 * (it != cpu_i).mean():7.4f} %, '
              f'от GPU {100 * (it != gpu_i).mean():7.4f} %')
    print(f'   кадр CPU против кадра GPU: {100 * (cpu_i != gpu_i).mean():.4f} % '
          f'({int((cpu_i != gpu_i).sum())} пикс.)')
    ins_c, ins_g = cpu_i >= MAXIT, gpu_i >= MAXIT
    print(f'   «в множестве» только на CPU: {int((ins_c & ~ins_g).sum())}, только на GPU: {int((ins_g & ~ins_c).sum())}')
    dd = np.abs(cpu_i - gpu_i)[cpu_i != gpu_i]
    print(f'   разница в итерациях у отличающихся: медиана {np.median(dd):.0f}, 90-й процентиль '
          f'{np.percentile(dd, 90):.0f}, максимум {dd.max()}')

    print('3) Цветные кадры: чем вызваны отличия пикселей')
    cpu = np.asarray(Image.open('../img/v23_cpu_1920x1080.png')).astype(int)
    gpu = np.asarray(Image.open('../img/v23_gpu_1920x1080.png')).astype(int)
    diff = np.abs(cpu - gpu).max(axis=2)
    same_it = cpu_i == gpu_i
    for lo, hi, lab in ((1, 1, '= 1'), (2, 16, '2..16'), (17, 255, '> 16')):
        m = (diff >= lo) & (diff <= hi)
        print(f'   отличие {lab:6s}: {int(m.sum()):6d} пикс., из них с одинаковым i {int((m & same_it).sum()):6d}, '
              f'с разным i {int((m & ~same_it).sum()):6d}')
    dmc, dmg = res['f64'][1], res['gpu'][1]
    both = same_it & (cpu_i >= MAXIT)
    rel = np.abs(dmc[both] - dmg[both].astype(f64)) / np.maximum(dmc[both], 1e-12)
    print(f'   точки множества с одинаковым i: отн. разница dmin (f64 vs модель gpu) — медиана {np.median(rel):.1e}, '
          f'максимум {rel.max():.1e}')


if __name__ == '__main__':
    main()
