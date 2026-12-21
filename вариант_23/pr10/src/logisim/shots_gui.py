"""ПР 10 (вариант 23): скриншоты настоящего GUI Logisim для аппаратной
замены знаков препинания на '.' (с ветвлением и без)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
from gui import Logisim, Panel  # noqa: E402

IMG = os.path.join(HERE, "../../img")
with Logisim(os.path.join(HERE, "pr10_replpunct.circ"), zoom=0.75) as L:
    p = Panel(L, dict(c=((80, 120), 8)))
    p.set(c=ord(","))                               # ',' (0x2C) — знак препинания -> '.' (0x2E)
    L.shot(os.path.join(IMG, "logisim_branch_comma.png"))
    p.set(c=ord("H"))                               # 'H' (0x48) — буква, не меняется
    L.shot(os.path.join(IMG, "logisim_branch_H.png"))
    L.open_circuit(1)                               # punct_nobranch
    q = Panel(L, dict(c=((80, 120), 8)))
    q.set(c=ord("!"))                               # '!' (0x21) -> '.' (0x2E)
    L.shot(os.path.join(IMG, "logisim_nobranch_excl.png"))
