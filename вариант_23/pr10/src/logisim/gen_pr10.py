"""Аппаратная реализация функции варианта 23 (замена знаков препинания на '.')
для Logisim 2.7.1.

pr10_replpunct.circ, две схемы (как в ассемблере):
  punct_branch   — «с ветвлением»: is_punct = OR четырёх проверок диапазонов
                   (lo ≤ c ≤ hi на беззнаковых компараторах) управляет
                   мультиплексором, выбирающим '.' (0x2E) либо исходный c;
  punct_nobranch — «без ветвления»: out = c XOR ((c XOR 0x2E) AND mask),
                   mask = is_punct, расширенный в 0xFF (знаково).
Диапазоны знаков препинания (ispunct, локаль C):
  0x21..0x2F, 0x3A..0x40, 0x5B..0x60, 0x7B..0x7E.
Обе схемы дают одинаковый результат для любого байта 0..255.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../tools/logisim"))
from lgen import Circuit, build  # noqa: E402

OUT = os.path.join(HERE, "pr10_replpunct.circ")

# (lo, hi, имя) каждого диапазона знаков препинания
RANGES = [(0x21, 0x2F, "A"), (0x3A, 0x40, "B"), (0x5B, 0x60, "C"), (0x7B, 0x7E, "D")]


def is_punct(c):
    """Общий блок: вход c (8 бит) -> сеть is_punct (1 бит), LED-индикатор.
    Для каждого диапазона: GE = c≥lo (GT∨EQ), LE = c≤hi (LT∨EQ), R = GE∧LE.
    is_punct = R_A ∨ R_B ∨ R_C ∨ R_D."""
    c.pin_in((80, 120), "c", width=8)
    c.add("wiring", "Probe", (300, 120), {0: ("c", "west", 20)}, radix="16", facing="west")

    y = 200
    rnets = []
    for lo, hi, nm in RANGES:
        c.const((80, y), lo, f"LO{nm}", width=8)
        c.const((80, y + 40), hi, f"HI{nm}", width=8)
        # компаратор c vs lo: GT=порт2, EQ=порт3
        c.add("arith", "Comparator", (320, y), {0: "c", 1: f"LO{nm}",
              2: (f"GT{nm}", "east", 20), 3: (f"EQ1{nm}", "east", 70)}, width=8, mode="unsigned")
        # компаратор c vs hi: LT=порт4, EQ=порт3
        c.add("arith", "Comparator", (320, y + 80), {0: "c", 1: f"HI{nm}",
              4: (f"LT{nm}", "east", 20), 3: (f"EQ2{nm}", "east", 70)}, width=8, mode="unsigned")
        c.add("gates", "OR Gate", (520, y), {0: f"GE{nm}", 1: (f"GT{nm}", "west", 20),
              2: (f"EQ1{nm}", "west", 60)}, size=30, inputs=2)      # c ≥ lo
        c.add("gates", "OR Gate", (520, y + 90), {0: f"LE{nm}", 1: (f"LT{nm}", "west", 20),
              2: (f"EQ2{nm}", "west", 60)}, size=30, inputs=2)      # c ≤ hi
        c.add("gates", "AND Gate", (700, y + 45), {0: f"R{nm}", 1: (f"GE{nm}", "west", 30),
              2: (f"LE{nm}", "west", 30)}, size=30, inputs=2)       # диапазон nm
        rnets.append(f"R{nm}")
        y += 200

    # is_punct = OR всех четырёх диапазонов
    c.add("gates", "OR Gate", (900, 430), {0: "ISP", 1: ("RA", "west", 30), 2: ("RB", "west", 70),
          3: ("RC", "west", 110), 4: ("RD", "west", 150)}, size=50, inputs=4)
    c.add("io", "LED", (1040, 430), {0: ("ISP", "west", 20)}, label="is_punct", labelloc="east")


def make_branch():
    c = Circuit("punct_branch")
    c.text((520, 30), "punct с ветвлением: if is_punct(c) then '.' (0x2E) else c (вариант 23)")
    is_punct(c)
    c.const((1080, 120), 0x2E, "DOT", width=8)   # '.'
    # мультиплексор: sel=is_punct -> 0x2E, иначе c
    c.add("plexers", "Multiplexer", (1320, 200), {0: ("c", "west", 20), 1: ("DOT", "west", 70),
          2: ("ISP", "south", 20), 3: ("OUT", "east", 30)}, select=1, width=8, enable="false")
    c.pin_out((1500, 200), "out", net="OUT", width=8)
    c.add("wiring", "Probe", (1500, 280), {0: ("OUT", "west", 20)}, radix="16", facing="west")
    return c


def make_nobranch():
    c = Circuit("punct_nobranch")
    c.text((520, 30), "punct без ветвления: out = c XOR ((c XOR 0x2E) AND mask) (вариант 23)")
    is_punct(c)
    c.const((1080, 120), 0x2E, "DOT", width=8)
    # mask = is_punct, расширенный в 0xFF (знаково)
    c.add("wiring", "Bit Extender", (1120, 430), {0: ("MASK", "east", 30), 1: ("ISP", "west", 30)},
          in_width=1, out_width=8, type="sign")
    # d = c XOR 0x2E
    c.add("gates", "XOR Gate", (1320, 130), {0: "DIFF", 1: ("c", "west", 60), 2: ("DOT", "west", 20)},
          size=30, inputs=2, width=8)
    # g = d AND mask
    c.add("gates", "AND Gate", (1520, 250), {0: "SEL", 1: ("DIFF", "west", 30), 2: ("MASK", "west", 70)},
          size=30, inputs=2, width=8)
    # out = c XOR g
    c.add("gates", "XOR Gate", (1720, 180), {0: "OUT", 1: ("c", "west", 100), 2: ("SEL", "west", 30)},
          size=30, inputs=2, width=8)
    c.pin_out((1900, 180), "out", net="OUT", width=8)
    c.add("wiring", "Probe", (1900, 260), {0: ("OUT", "west", 20)}, radix="16", facing="west")
    return c


if __name__ == "__main__":
    build([make_branch(), make_nobranch()], OUT, main="punct_branch")
    print("wrote", OUT)
