# ПР 10 (вариант 23): кросс-сборка под RISC-V, запуск в qemu-riscv64.
# Перед запуском: source ../../../.tools/env.sh
CC      = riscv64-linux-gnu-gcc
AS_CC   = riscv64-linux-gnu-gcc
LD      = riscv64-linux-gnu-ld
OBJDUMP = riscv64-linux-gnu-objdump
QEMU    = qemu-riscv64
CFLAGS  = -O2 -static -mno-relax

.PHONY: all task1 task2 task3 task4 run clean

all: task1 task2 task3 task4

# ---- №1: три версии toupper в одном цикле ----
task1: bench_upper
bench_upper: bench_upper.c toupper1.S toupper2.S toupper3.S bench_common.h
	$(CC) $(CFLAGS) -o $@ bench_upper.c toupper1.S toupper2.S toupper3.S

# ---- №2: замена знаков препинания на '.' (C и ассемблер) ----
task2: replpunct_bench replpunct_O2 replpunct_O0.s replpunct_O2.s replpunct_O2.objdump
replpunct_bench: replpunct_bench.c replpunct.c replpunct_asm.S bench_common.h
	$(CC) $(CFLAGS) -DNO_MAIN -o $@ replpunct_bench.c replpunct.c replpunct_asm.S
replpunct_O2: replpunct.c
	$(CC) $(CFLAGS) -o $@ $<
replpunct_O0.s: replpunct.c
	$(CC) -O0 -S -fno-asynchronous-unwind-tables -o $@ $<
replpunct_O2.s: replpunct.c
	$(CC) -O2 -S -fno-asynchronous-unwind-tables -o $@ $<
replpunct_O2.objdump: replpunct_O2
	$(OBJDUMP) -d --no-show-raw-insn $< > $@

# ---- №3: «восстановленный» Ghidra код ----
task3: ghidra_restored
ghidra_restored: ghidra_restored.c
	$(CC) $(CFLAGS) -o $@ $<

# ---- №4: листинги 10.13-10.14 (makefile по листингу 10.18) ----
# адрес DownloadCreditCardNumbers взят из objdump обычной сборки
OVERRIDE_ADDR ?= 0x100e8
task4: creditcard creditcardpie uppercanary
creditcard.o: creditcard.S
	$(AS_CC) -mno-relax -DOVERRIDE_ADDR=$(OVERRIDE_ADDR) -c $< -o $@
upper.o: upper.S
	$(AS_CC) -mno-relax -c $< -o $@
creditcard: creditcard.o upper.o
	$(LD) -o $@ creditcard.o upper.o
creditcardpie: creditcard.o upper.o
	$(LD) -pie -o $@ creditcard.o upper.o
uppercanary: upper.c
	$(CC) -o $@ -fstack-protector-all -O3 $<

clean:
	rm -f bench_upper replpunct_bench replpunct_O2 replpunct_O?.s *.objdump \
	      ghidra_restored creditcard creditcardpie uppercanary *.o
