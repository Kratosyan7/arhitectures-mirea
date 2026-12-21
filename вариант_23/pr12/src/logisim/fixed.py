"""Модель схемы pr12_v23.circ на Python (та же арифметика, что в Logisim).

Числа zx, zy, cx, cy — 16-битный дополнительный код Q4.12 (шаг 1/4096,
диапазон [-8; 8)). Произведения 32-битные (Q8.24); из разности
zx^2 - zy^2 берутся биты 27..12, из zx*zy — биты 26..11 (это сразу 2*zx*zy).
|z|^2 = zx^2 + zy^2 в Q8.24 сравнивается с порогом 4.0 = 0x04000000.
Ловушка орбиты: регистр DMIN (32 бита, Q8.24) хранит минимум |z_n|^2.

Порядок работы линии (совпадает с циклом ядра варианта 23):
  LOAD:  z <- c (z1 = c, так как z0 = 0), N <- 1, DMIN <- 0xFFFFFFFF;
  ITER:  если |z|^2 <= 4 (линия активна): DMIN <- min(DMIN, |z|^2),
         z <- z^2 + c, N <- N + 1; иначе регистры не меняются (маска).
Общий счётчик STEP после LOAD равен 1 и растёт на 1 за такт; halt = 1,
когда STEP = MAXSTEP или ушли все линии.

python fixed.py — трасса по тактам и сравнение с расчётом в double.
"""
import math

FRAC = 12
W, H = 1920, 1080
ZOOM, OFF_X, OFF_Y = 1.35, -0.74, 0.08
TRAP_SCALE = 30.0
MAXSTEP = 32
BAIL = 4 << 24                      # 4.0 в Q8.24
DMIN0 = 0xFFFFFFFF

# Четыре пикселя одной строки кадра 1920x1080 (y = 400): линии уходят на
# разных шагах, одна точка лежит в множестве.
PIXEL_XY = [(560, 400), (960, 400), (724, 400), (1400, 400)]


def wrap(v, bits):
    v &= (1 << bits) - 1
    return v - (1 << bits) if v >> (bits - 1) else v


def q(v):
    return wrap(round(v * (1 << FRAC)), 16)


def hex16(v):
    return f'{v & 0xFFFF:04x}'


def pixel_c(x, y):
    cx = x / (W - 1) * 2 - 1
    cy = y / (H - 1) * 2 - 1
    return cx * (W / H) / ZOOM + OFF_X, -cy / ZOOM + OFF_Y


PIXELS = [(x, y, q(pixel_c(x, y)[0]), q(pixel_c(x, y)[1])) for x, y in PIXEL_XY]


def r2_of(zx, zy):
    return wrap(wrap(zx * zx, 32) + wrap(zy * zy, 32), 32)


def lane_next(zx, zy, cx, cy):
    xx, yy, xy = wrap(zx * zx, 32), wrap(zy * zy, 32), wrap(zx * zy, 32)
    re = wrap(xx - yy, 32)
    return wrap(wrap(re >> 12, 16) + cx, 16), wrap(wrap(xy >> 11, 16) + cy, 16)


def simulate(maxstep=MAXSTEP):
    """Состояние после каждого такта: (STEP, [(zx, zy, N, DMIN)], [ESC])."""
    lanes = [[cx, cy, 1, DMIN0] for (_, _, cx, cy) in PIXELS]
    trace, step = [], 1
    while True:
        escs = [r2_of(l[0], l[1]) > BAIL for l in lanes]
        trace.append((step, [tuple(l) for l in lanes], escs))
        if step == maxstep or all(escs):
            break
        for l, e, (_, _, cx, cy) in zip(lanes, escs, PIXELS):
            if not e:
                r2 = r2_of(l[0], l[1])
                l[3] = min(l[3], r2)
                l[0], l[1] = lane_next(l[0], l[1], cx, cy)
                l[2] += 1
        step += 1
    return trace


def double_lane(x, y, maxit=MAXSTEP):
    """То же в double, как CPU-канал стенда: (N, dmin)."""
    pr, pi = pixel_c(x, y)
    zx, zy, i, dmin = pr, pi, 1, 1e9
    r2 = zx * zx + zy * zy
    while i < maxit and r2 <= 4:
        dmin = min(dmin, r2)
        zx, zy = zx * zx - zy * zy + pr, 2 * zx * zy + pi
        r2 = zx * zx + zy * zy
        i += 1
    return i, dmin


def trap(dmin):
    return math.exp(-TRAP_SCALE * dmin)


if __name__ == '__main__':
    print(f'MAXSTEP = {MAXSTEP}, порог 4.0 = {BAIL:#010x}')
    for i, (x, y, cx, cy) in enumerate(PIXELS):
        pr, pi = pixel_c(x, y)
        print(f'lane{i}: пиксель ({x},{y}) c = {pr:+.4f} {pi:+.4f}i -> Q4.12 {hex16(cx)} {hex16(cy)}')
    tr = simulate()
    for step, lanes, escs in tr:
        print(f'STEP={step:2d} ' + ' | '.join(f'{hex16(zx)} {hex16(zy)} N={n:2d} {"ESC" if e else "act"}'
                                         for (zx, zy, n, _), e in zip(lanes, escs)))
    print('итог (Q4.12 против double):')
    for i, ((x, y, _, _), (_, _, n, dm)) in enumerate(zip(PIXELS, tr[-1][1])):
        nd, dd = double_lane(x, y)
        print(f'  lane{i}: N = {n:2d}, DMIN = {dm:#010x} = {dm / 2**24:.5f}, trap = {trap(dm / 2**24):.4f} | '
              f'double: N = {nd:2d}, dmin = {dd:.5f}, trap = {trap(dd):.4f}')
