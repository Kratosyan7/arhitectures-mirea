"""Скриншоты настоящего GUI Logisim 2.7.1 (Xvfb) для ПР 12, вариант 23.
Один Ctrl+T — полтакта: 1-е нажатие — LOAD (STEP = 1), далее каждые
2 нажатия — одна итерация (STEP = 1 + k после 1 + 2k нажатий)."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
import xshot  # noqa: E402
from gui import Logisim  # noqa: E402

IMG = os.path.join(HERE, "../../img")
LANE0 = (760, 80)   # точка вставки lane0 в simt4
CLICK = (LANE0[0] + 20, LANE0[1] + 60)
MENU_DY = int(os.environ.get("MENU_DY", "50"))

with Logisim(os.path.join(HERE, "pr12_v23.circ")) as L:
    L.tick(39)                                   # STEP = 20
    L.shot(os.path.join(IMG, "logisim_simt4.png"))
    xshot.key("ctrl+r"); time.sleep(1.0)
    # Ctrl+R сбрасывает регистры, но не генератор: после 39 нажатий CLK = 1,
    # поэтому первое нажатие даёт спад, а 64 нажатия — 32 фронта (STEP = 32)
    L.tick(64)
    L.shot(os.path.join(IMG, "logisim_simt4_final.png"))
    xshot.key("ctrl+r"); time.sleep(0.5); L.tick(4)    # CLK снова 1: 4 нажатия = 2 фронта, STEP = 2
    sx, sy = L.to_screen(*CLICK)
    xshot.click(round(sx), round(sy), button=3)
    time.sleep(0.8)
    if os.environ.get("MENU_SHOT"):
        L.shot(os.path.join(HERE, "_menu.png"), box=None)
    xshot.click(round(sx) + 59, round(sy) + MENU_DY)   # пункт «View mandel_lane»
    time.sleep(1.0)
    L.shot(os.path.join(IMG, "logisim_lane.png"))
