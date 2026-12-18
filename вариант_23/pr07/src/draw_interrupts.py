"""Ход вычислительного процесса при обработке прерываний по шаблону рис. 7.1 — вариант 23.

Линии IRQ в порядке перечисления устройств: IRQ0 — HDD, IRQ1 — Мышь, IRQ2 — Геймпад, IRQ3 — Сканер.
Команда 0x5F23 прикладной программы — прерывание от Мыши (IRQ1);
команда 0x00FA ПОП Мыши — прерывание от HDD (IRQ0, приоритет выше) => вложенная обработка.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "interrupts_v23.png")
C_MAIN, C_MOUSE, C_HDD = "#15803d", "#1e40af", "#b91c1c"   # прикладная программа / ПОП Мыши / ПОП HDD

fig, ax = plt.subplots(figsize=(13, 9.8), dpi=150)
ax.set_xlim(0, 1300)
ax.set_ylim(980, 0)
ax.axis("off")


def column(x, y, w, h, texts, bold=(), size=9):
    """Столбец ячеек памяти; возвращает y-центр каждой ячейки."""
    centers = []
    for i, t in enumerate(texts):
        ax.add_patch(Rectangle((x, y + i * h), w, h, fill=False, lw=1.2))
        ax.text(x + w / 2, y + i * h + h / 2, t, ha="center", va="center", fontsize=size,
                fontweight="bold" if i in bold else "normal")
        centers.append(y + i * h + h / 2)
    return centers


def arrow(pts, color, num, at):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=1.8, solid_joinstyle="miter")
    ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8))
    ax.text(*at, str(num), color=color, fontsize=11, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))


# ---------- таблица векторов прерываний ----------
ax.text(205, 30, "Interruption\nDescriptor Table", ha="center", va="center", fontsize=10, fontweight="bold")
IX, IY, IW, IH = 70, 70, 270, 32
idt = [("IRQ0", "HDD", "0x0065", C_HDD), ("IRQ1", "Мышь", "0x00C9", C_MOUSE),
       ("IRQ2", "Геймпад", "0x012D", "black"), ("IRQ3", "Сканер", "0x0191", "black")]
for i, (irq, dev, vec, col) in enumerate(idt):
    y = IY + IH * i
    ax.add_patch(Rectangle((IX, y), IW, IH, fill=False, lw=1.2))
    ax.add_patch(Rectangle((IX, y + 16), 42, 16, fill=False, lw=0.8))
    ax.add_patch(Rectangle((IX + IW - 42, y + 16), 42, 16, fill=False, lw=0.8))
    ax.text(IX + 21, y + 24, irq, fontsize=7, ha="center", va="center")
    ax.text(IX + IW - 21, y + 24, vec, fontsize=7, ha="center", va="center")
    ax.text(IX + IW / 2, y + 14, dev, fontsize=10, ha="center", va="center", fontweight="bold", color=col)


def idt_row(k):
    return IY + IH * k + 16


# ---------- регистр IDTR ----------
ax.text(440, 72, "Регистр IDT", ha="center", fontsize=10, fontweight="bold")
column(385, 82, 110, 34, ["Вектор адреса\nпрерывания"], size=8)

# ---------- прикладная программа ----------
MX, MY, MW, MH = 575, 105, 130, 24
ax.text(MX + MW / 2, 95, "Осн. программа", ha="center", fontsize=10, fontweight="bold")
main = column(MX, MY, MW, MH, ["0x1000", "", "", "", "0x5F23", "0x5F24", "", "", "", "", "0x8000"],
              bold=(0, 4, 5, 10))

# ---------- стек ----------
SX, SY, SW, SH = 385, 600, 130, 24
ax.text(SX + SW / 2, 590, "СТЕК", ha="center", fontsize=10, fontweight="bold")
stk = column(SX, SY, SW, SH, ["...", "...", "...", "...", "0x00FB", "0x5F24"], bold=(4, 5))
ax.text(SX - 6, SY + 8, "Вершина", fontsize=7, ha="right")
ax.text(SX + SW / 2, SY + 6 * SH + 14, "Дно", fontsize=7, ha="center")
S_TOP, S_BOT = stk[4], stk[5]          # ячейки с 0x00FB и 0x5F24

# ---------- области ПОП ----------
PX, PW, PH = 1090, 130, 21
ax.text(PX + PW / 2, 30, "ПОП", ha="center", fontsize=10, fontweight="bold")
isr = {
    "HDD": ["0x0065", "...", "...", "...", "...", "...", "0x00C8"],
    "Мышь": ["0x00C9", "...", "0x00FA", "0x00FB", "...", "...", "0x012C"],
    "Геймпад": ["0x012D", "...", "...", "...", "0x0190"],
    "Сканер": ["0x0191", "...", "...", "...", "0x01F4"],
}
row = {}
y = 42
for dev, texts in isr.items():
    bold = (0, len(texts) - 1) + ((2, 3) if dev == "Мышь" else ())
    for t, cy in zip(texts, column(PX, y, PW, PH, texts, bold=bold)):
        row[(dev, t)] = cy
    ax.text(PX + PW + 50, y + len(texts) * PH / 2, dev, rotation=90, va="center", fontsize=9, color="gray")
    y += len(texts) * PH + 10

R = PX + PW - 12   # линия «выполнения» внутри столбца ПОП
CM = MX + MW / 2   # линия «выполнения» внутри столбца программы

# 1 — прикладная программа выполняется до команды 0x5F23
arrow([(CM, main[0] + 10), (CM, main[4] - 10)], C_MAIN, 1, (CM + 14, main[2]))
# 2 — после команды 0x5F23 адрес 0x5F24 уходит в стек
arrow([(MX, main[4]), (545, main[4]), (545, S_BOT + 8), (SX + SW, S_BOT + 8)], C_MAIN, 2, (545, 430))
# 3 — запрос по линии IRQ1 (Мышь) — строка IDT
arrow([(SX + 10, S_BOT + 16), (130, S_BOT + 16), (130, idt_row(1)), (IX, idt_row(1))], C_MAIN, 3, (130, 450))
# 4 — вектор 0x00C9 из регистра IDT — начало ПОП Мыши
m0 = row[("Мышь", "0x00C9")]
arrow([(440, 116), (440, 480), (1030, 480), (1030, m0), (PX, m0)], C_MOUSE, 4, (800, 480))
# 5 — ПОП Мыши выполняется до команды 0x00FA
mfa = row[("Мышь", "0x00FA")]
arrow([(R, m0 + 6), (R, mfa - 6)], C_MOUSE, 5, (PX + PW + 24, (m0 + mfa) / 2))
# 6 — адрес 0x00FB заносится в стек поверх 0x5F24
arrow([(PX, mfa), (1060, mfa), (1060, 820), (SX + SW + 30, 820), (SX + SW + 30, S_TOP + 6),
       (SX + SW, S_TOP + 6)], C_MOUSE, 6, (800, 820))
# 7 — запрос по линии IRQ0 (HDD) — строка IDT
arrow([(SX + 20, S_TOP), (100, S_TOP), (100, idt_row(0)), (IX, idt_row(0))], C_MOUSE, 7, (100, 400))
# 8 — вектор 0x0065 — начало ПОП HDD
h0 = row[("HDD", "0x0065")]
arrow([(495, 99), (560, 99), (560, h0), (PX, h0)], C_HDD, 8, (800, h0))
# 9 — ПОП HDD выполняется полностью
hend = row[("HDD", "0x00C8")]
arrow([(R, h0 + 6), (R, hend - 6)], C_HDD, 9, (PX + PW + 24, (h0 + hend) / 2))
# 10 — IRET: с вершины стека снимается 0x00FB
arrow([(PX, hend), (1070, hend), (1070, 845), (SX + SW + 50, 845), (SX + SW + 50, S_TOP - 4),
       (SX + SW, S_TOP - 4)], C_HDD, 10, (800, 845))
# 11 — переход на 0x00FB (продолжение ПОП Мыши)
mfb = row[("Мышь", "0x00FB")]
arrow([(SX, S_TOP + 8), (360, S_TOP + 8), (360, 872), (1080, 872), (1080, mfb), (PX, mfb)], C_HDD, 11,
      (800, 872))
# 12 — ПОП Мыши дорабатывает до 0x012C
mend = row[("Мышь", "0x012C")]
arrow([(R, mfb + 6), (R, mend - 6)], C_MOUSE, 12, (PX + PW + 24, (mfb + mend) / 2))
# 13 — IRET: из стека снимается 0x5F24
arrow([(PX, mend), (1040, mend), (1040, 900), (SX + SW + 70, 900), (SX + SW + 70, S_BOT + 14),
       (SX + SW, S_BOT + 14)], C_MOUSE, 13, (800, 900))
# 14 — переход на 0x5F24 (продолжение прикладной программы)
arrow([(SX, S_BOT + 2), (340, S_BOT + 2), (340, 530), (560, 530), (560, main[5]), (MX, main[5])], C_MAIN, 14,
      (450, 530))
# 15 — прикладная программа выполняется до 0x8000
arrow([(CM, main[5] + 10), (CM, main[10] - 10)], C_MAIN, 15, (CM + 14, main[8]))

ax.legend(handles=[Line2D([], [], color=C_MAIN, lw=2, label="прерывание прикладной программы"),
                   Line2D([], [], color=C_MOUSE, lw=2, label="ПОП Мыши (IRQ1)"),
                   Line2D([], [], color=C_HDD, lw=2, label="вложенное прерывание HDD (IRQ0)")],
          loc="upper left", bbox_to_anchor=(150, 300), bbox_transform=ax.transData, fontsize=8, frameon=True)
ax.text(650, 955, "Мышь (IRQ1) — на команде 0x5F23 прикладной программы; "
        "HDD (IRQ0, приоритет выше) — на команде 0x00FA ПОП Мыши",
        ha="center", fontsize=10, style="italic")
plt.savefig(OUT, bbox_inches="tight", facecolor="white")
print("saved", os.path.normpath(OUT))
