# Скриншоты Logisim для практики 8 (вариант 23)

Схема: `вариант_23/pr08/src/logisim/riscv_decoder.circ` (единственная схема `riscv_decoder`).
Генерируется скриптом `gen_riscv_decoder.py`, снимки делает `shots_gui.py` в настоящем окне
Logisim 2.7.1 на виртуальном дисплее Xvfb (`DISPLAY=:82`). Входы выставляются инструментом
Poke (щелчками по битам пинов).

| Картинка | Входы | Ожидаемое состояние |
|---|---|---|
| `img/logisim_decoder_li.png` | `sel` = 011, `rs1_val` = 0 | instr = 02600613 (`li a2,38` = `addi a2,x0,38`); opcode = 0010011, rd = 01100 (x12 = a2), funct3 = 000, rs1 = 00000, imm12 = 0000 0010 0110; is_addi = 1; imm (dec) = 38; result (hex) = 00000026 |
| `img/logisim_decoder_addi.png` | `sel` = 010, `rs1_val` = 0x000110EC | instr = 01858593 (`addi a1,a1,24`); rd = rs1 = 01011 (a1), imm = 24; is_addi = 1; result (hex) = 00011104 – значение a1 после этой команды в gdb |
| `img/logisim_decoder_j.png` | `sel` = 110, `rs1_val` = 0 | instr = fe9ff06f (`j main_app` = `jal x0,-24`); opcode = 1101111, funct3 = 111; is_addi = 0 |
