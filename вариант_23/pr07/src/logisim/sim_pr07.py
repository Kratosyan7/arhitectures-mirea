"""Прогон сценария варианта 23 в движке Logisim (lsim.js run) — протокол в sim_log.txt.

Мышь (IRQ1) на команде 0x5F23 основной программы, затем HDD (IRQ0) на команде 0x00FA ПОП Мыши.
Дополнительно проверяется, что запрос Сканера (IRQ3) во время ПОП Мыши не принимается.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
from lgen import run  # noqa: E402

PC = "PC (текущая команда)"
CLK = "CLK=1;CLK=0"
steps = [
    "print:исходное состояние",
    f"{PC}=0x5F23;IRQ1 Мышь=1", "print:IRQ1 (Мышь) на команде 0x5F23",
    CLK, "print:переход в ПОП Мыши",
    f"IRQ1 Мышь=0;{PC}=0x00E0;IRQ3 Сканер=1", "print:IRQ3 (Сканер) в ПОП Мыши — отклонён",
    f"IRQ3 Сканер=0;{PC}=0x00FA;IRQ0 HDD=1", "print:IRQ0 (HDD) на команде 0x00FA",
    CLK, "print:переход в ПОП HDD",
    "IRQ0 HDD=0;IRET=1", CLK, "print:IRET из ПОП HDD",
    CLK, "print:IRET из ПОП Мыши",
]
out = run(os.path.join(HERE, "pr07_pic.circ"), "PIC", ";".join(steps))
with open(os.path.join(HERE, "sim_log.txt"), "w", encoding="utf-8") as f:
    f.write(out)
print(out, end="")
