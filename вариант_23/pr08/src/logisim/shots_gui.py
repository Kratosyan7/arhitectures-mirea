"""Снимки настоящего окна Logisim 2.7.1 для пр. 8, вариант 23 (входы – по SCREENSHOTS.md).
Запуск: DISPLAY=:82 .tools/venv/bin/python вариант_23/pr08/src/logisim/shots_gui.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
from gui import Logisim, Panel  # noqa: E402

IMG = os.path.join(HERE, "../../img")
with Logisim(os.path.join(HERE, "riscv_decoder.circ")) as L:
    p = Panel(L, dict(sel=((560, 320), 3, "north"), rs1=((760, 900), 32)))
    p.set(sel=3)                       # li a2,38 = addi a2,x0,38
    L.shot(os.path.join(IMG, "logisim_decoder_li.png"))
    p.set(sel=2, rs1=0x000110EC)       # addi a1,a1,24 при a1 = 0x110ec (из gdb)
    L.shot(os.path.join(IMG, "logisim_decoder_addi.png"))
    p.set(sel=6, rs1=0)                # j main_app = jal x0,-24
    L.shot(os.path.join(IMG, "logisim_decoder_j.png"))
