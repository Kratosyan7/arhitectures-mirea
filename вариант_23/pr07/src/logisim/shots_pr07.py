"""Скриншоты настоящего GUI Logisim для пр.7, вариант 23: прерывание Мыши, затем вложенное прерывание HDD."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
from gui import Logisim, Panel  # noqa: E402

IMG = os.path.join(HERE, "../../img")
PINS = {f"IRQ{k}": ((240, 110 + 50 * k), 1) for k in range(4)}
PINS.update(PC=((240, 340), 16), IRET=((240, 430), 1), CLK=((240, 480), 1))


def shot(name):
    L.shot(os.path.join(IMG, name))


with Logisim(os.path.join(HERE, "pr07_pic.circ"), zoom=0.75) as L:
    p = Panel(L, PINS)
    p.set(PC=0x5F23, IRQ1=1)          # команда 0x5F23 прикладной программы, запрос Мыши
    shot("logisim_pic_1_irq1.png")
    p.pulse("CLK")                    # переход в ПОП Мыши (вектор 0x00C9), в стек 0x5F24
    shot("logisim_pic_2_isr_mouse.png")
    p.set(IRQ1=0, PC=0x00E0, IRQ3=1)  # внутри ПОП Мыши запрос Сканера (ниже приоритет) — отклоняется
    shot("logisim_pic_3_irq3_blocked.png")
    p.set(IRQ3=0, PC=0x00FA, IRQ0=1)  # команда 0x00FA ПОП Мыши, запрос HDD (выше приоритет)
    shot("logisim_pic_4_irq0.png")
    p.pulse("CLK")                    # переход в ПОП HDD (вектор 0x0065), в стек 0x00FB
    shot("logisim_pic_5_isr_hdd.png")
    p.set(IRQ0=0, IRET=1)
    p.pulse("CLK")                    # IRET: возврат в ПОП Мыши по адресу 0x00FB
    shot("logisim_pic_6_ret_hdd.png")
    p.pulse("CLK")                    # IRET: возврат в прикладную программу по адресу 0x5F24
    shot("logisim_pic_7_ret_main.png")
