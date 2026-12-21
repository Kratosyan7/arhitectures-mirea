"""Скриншоты страницы стенда для отчёта: в новой вкладке вариант 23
считается дважды (первый прогон — прогрев), снимается видимая часть
окна 1400x1650 (без длинного лога). Метрики второго прогона печатаются."""
from cdp import Tab

for w, h, name in ((1920, 1080, 'page_variant'), (3840, 2160, 'page_3840x2160')):
    tab = Tab()
    tab.set_viewport(1400, 1650)
    tab.goto('http://localhost:8823/index.html', wait=2.0)
    tab.eval(f'runVariant({{width: {w}, height: {h}}})')
    r = tab.eval(f'runVariant({{width: {w}, height: {h}}})')
    tab.eval('window.scrollTo(0, 0)')
    tab.screenshot(f'../img/{name}.png', full=False)
    print(f'{name}: {w}x{h} cpu={r["cpuMs"]:.1f} ms gpu={r["gpuMs"]:.1f} ms speedup={r["speedup"]} '
          f'mean={r["meanDiff"]} max={r["maxDiff"]}', flush=True)
    tab.close()
