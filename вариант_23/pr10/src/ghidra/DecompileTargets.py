# -*- coding: utf-8 -*-
# ПР 10, задание №3 (вариант 23). Пост-скрипт Ghidra (Jython) для headless-режима:
# после автоанализа декомпилирует функции my_replpunct и main и печатает C-код.
# Запуск: analyzeHeadless <проект> <имя> -import replpunct_O2 -postScript DecompileTargets.py
from ghidra.app.decompiler import DecompInterface
from ghidra.util.task import ConsoleTaskMonitor

WANTED = ["my_replpunct", "main"]

prog = getCurrentProgram()
ifc = DecompInterface()
ifc.openProgram(prog)
mon = ConsoleTaskMonitor()

funcs = dict((f.getName(), f) for f in prog.getFunctionManager().getFunctions(True)
             if f.getName() in WANTED)
for name in WANTED:
    print("")
    print("######## Ghidra decompile: %s ########" % name)
    f = funcs.get(name)
    if f is None:
        print("// not found: %s" % name)
        continue
    print("// entry point: %s" % f.getEntryPoint())
    res = ifc.decompileFunction(f, 120, mon)
    if res is None or not res.decompileCompleted():
        print("// decompilation failed: %s" % name)
    else:
        print(res.getDecompiledFunction().getC())
